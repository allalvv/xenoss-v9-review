"""Regression tests for the V9 notebook runner.

Run from the repository root.
    python -m unittest _eval/test_runner.py
"""

import copy
import errno
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run  # noqa: E402


def fake_notebook(text):
    return nbformat.v4.new_notebook(
        cells=[nbformat.v4.new_code_cell("pass", outputs=[nbformat.v4.new_output("stream", name="stdout", text=text)])]
    )


class ProgressTests(unittest.TestCase):
    def test_counts_code_cells_without_printing_source(self):
        stream = io.StringIO()
        cell = nbformat.v4.new_code_cell("private_input")
        with redirect_stdout(stream), mock.patch.object(run, "monotonic", return_value=31.5):
            with run.CellProgress(40, 7.0) as progress:
                progress(cell=cell, cell_index=2)
                progress(cell=cell, cell_index=5)
                progress.report()
        self.assertIn("Running cell 2/40 | 24s elapsed", stream.getvalue())
        self.assertNotIn("private_input", stream.getvalue())
        self.assertNotIn("\r", stream.getvalue())

    def test_interactive_timer_stops_on_error(self):
        stream = io.StringIO()
        stream.isatty = lambda: True
        with redirect_stdout(stream), self.assertRaisesRegex(RuntimeError, "interrupted"):
            with run.CellProgress(2, run.monotonic()) as progress:
                progress(cell=nbformat.v4.new_code_cell("pass"), cell_index=1)
                progress.report()
                raise RuntimeError("interrupted")
        self.assertIn("\rRunning cell 1/2", stream.getvalue())
        self.assertTrue(stream.getvalue().endswith("\n"))
        self.assertFalse(progress.timer.is_alive())


class SignatureTests(unittest.TestCase):
    def test_version_only_change_is_reported_as_drift(self):
        saved = fake_notebook("Python 3.13.18 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        executed = fake_notebook("Python 3.13.17 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        mismatches, drift = run.compare_notebooks(saved, executed)
        self.assertEqual(mismatches, [])
        self.assertEqual(drift, [1])

    def test_patch_change_is_drift_but_minor_change_is_mismatch(self):
        saved = fake_notebook("Python 3.13.18 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        patch = fake_notebook("Python 3.13.19 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        minor = fake_notebook("Python 3.14.0 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        self.assertEqual(run.compare_notebooks(saved, patch), ([], [1]))
        self.assertEqual(run.compare_notebooks(saved, minor), ([1], []))

    def test_changed_input_hash_is_a_mismatch(self):
        saved = fake_notebook("Python 3.13.18 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 abc\n")
        executed = fake_notebook("Python 3.13.18 NumPy 2.5.5 scikit-learn 1.10.0\nInput SHA256 def\n")
        mismatches, drift = run.compare_notebooks(saved, executed)
        self.assertEqual(mismatches, [1])
        self.assertEqual(drift, [])

    def test_changed_metric_is_a_mismatch(self):
        saved = fake_notebook("Overall Brier 0.176 | Log loss 0.534\n")
        executed = fake_notebook("Overall Brier 0.177 | Log loss 0.534\n")
        mismatches, drift = run.compare_notebooks(saved, executed)
        self.assertEqual(mismatches, [1])
        self.assertEqual(drift, [])


class SaveSubmissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "Sales_Reply_Analysis.ipynb"
        self.notebook = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("print(1)")])
        nbformat.write(self.notebook, self.path)
        self.original = self.path.read_bytes()

    def test_successful_stage_replaces_target(self):
        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        real_exchange = run._exchange

        def exchange_or_skip(staged, target):
            if not real_exchange(staged, target):
                raise unittest.SkipTest("atomic exchange is unavailable in this environment")
            return True

        with mock.patch.object(run, "_exchange", side_effect=exchange_or_skip):
            preserved = run.save_submission(updated, self.original, path=self.path)
        saved = nbformat.read(self.path, as_version=4)
        self.assertEqual(saved.cells[0].source, "print(2)")
        self.assertEqual(preserved.read_bytes(), self.original)
        self.assertEqual(sorted(p.name for p in self.path.parent.iterdir()), sorted([self.path.name, preserved.name]))

    def test_failed_staging_preserves_original(self):
        with mock.patch.object(run.nbformat, "write", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                run.save_submission(self.notebook, self.original, path=self.path)
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_save_immediately_before_exchange_preserves_edit(self):
        edited = self.original + b"\nconcurrent edit\n"
        real_exchange = run._exchange
        calls = 0

        def exchange_after_save(staged, target):
            nonlocal calls
            calls += 1
            if calls == 1:
                target.write_bytes(edited)
            if not real_exchange(staged, target):
                raise unittest.SkipTest("atomic exchange is unavailable in this environment")
            return True

        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", side_effect=exchange_after_save):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)
        message = str(raised.exception)
        self.assertIn("changed during execution", message)
        self.assertEqual(self.path.read_bytes(), edited)
        preserved = [p for p in self.path.parent.iterdir() if p != self.path]
        self.assertEqual(len(preserved), 1)
        self.assertIn(str(preserved[0]), message)
        self.assertEqual(nbformat.read(preserved[0], as_version=4).cells[0].source, "print(2)")

    def test_save_detects_edit_immediately_after_exchange(self):
        edited = self.original + b"\nconcurrent edit after exchange\n"
        real_exchange = run._exchange

        def exchange_then_edit(staged, target):
            if not real_exchange(staged, target):
                raise unittest.SkipTest("atomic exchange is unavailable in this environment")
            target.write_bytes(edited)
            return True

        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", side_effect=exchange_then_edit):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)

        message = str(raised.exception)
        self.assertIn("immediately after the atomic swap", message)
        self.assertEqual(self.path.read_bytes(), edited)
        preserved = [path for path in self.path.parent.iterdir() if path != self.path]
        self.assertEqual(len(preserved), 1)
        self.assertIn(str(preserved[0]), message)
        self.assertEqual(preserved[0].read_bytes(), self.original)

    def test_rollback_error_preserves_displaced_notebook_at_reported_path(self):
        edited = self.original + b"\nconcurrent edit before rollback\n"
        real_exchange = run._exchange
        calls = 0

        def exchange_then_fail(staged, target):
            nonlocal calls
            calls += 1
            if calls == 1:
                target.write_bytes(edited)
                if not real_exchange(staged, target):
                    raise unittest.SkipTest("atomic exchange is unavailable in this environment")
                return True
            raise OSError("simulated rollback failure")

        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", side_effect=exchange_then_fail):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)
        message = str(raised.exception)
        preserved = [p for p in self.path.parent.iterdir() if p != self.path]
        self.assertEqual(len(preserved), 1)
        self.assertIn(str(preserved[0]), message)
        self.assertEqual(preserved[0].read_bytes(), edited)
        self.assertEqual(nbformat.read(self.path, as_version=4).cells[0].source, "print(2)")

    def test_second_save_during_rollback_preserves_newer_edit(self):
        edited_first = self.original + b"\nfirst concurrent edit\n"
        edited_second = self.original + b"\nsecond concurrent edit\n"
        real_exchange = run._exchange
        calls = 0

        def exchange_with_two_saves(staged, target):
            nonlocal calls
            calls += 1
            if calls == 1:
                target.write_bytes(edited_first)
            elif calls == 2:
                target.write_bytes(edited_second)
            if not real_exchange(staged, target):
                raise unittest.SkipTest("atomic exchange is unavailable in this environment")
            return True

        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", side_effect=exchange_with_two_saves):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)
        message = str(raised.exception)
        self.assertEqual(self.path.read_bytes(), edited_first)
        preserved = [p for p in self.path.parent.iterdir() if p != self.path]
        self.assertEqual(len(preserved), 1)
        self.assertIn(str(preserved[0]), message)
        self.assertEqual(preserved[0].read_bytes(), edited_second)

    def test_success_preserves_in_place_write_to_displaced_notebook(self):
        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        real_exchange = run._exchange
        descriptor = open(self.path, "r+b")
        self.addCleanup(descriptor.close)

        def exchange_or_skip(staged, target):
            if not real_exchange(staged, target):
                raise unittest.SkipTest("atomic exchange is unavailable in this environment")
            return True

        with mock.patch.object(run, "_exchange", side_effect=exchange_or_skip):
            preserved = run.save_submission(updated, self.original, path=self.path)
        late_edit = b"late in-place edit through an already-open descriptor"
        descriptor.seek(0)
        descriptor.truncate()
        descriptor.write(late_edit)
        descriptor.flush()
        self.assertEqual(preserved.read_bytes(), late_edit)

    def test_fallback_does_not_overwrite_existing_updated_copy(self):
        destination = self.path.with_name("Sales_Reply_Analysis.updated.ipynb")
        destination.write_bytes(b"previous updated copy")
        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", return_value=False):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)
        self.assertIn("updated-2.ipynb", str(raised.exception))
        self.assertEqual(destination.read_bytes(), b"previous updated copy")
        second = self.path.with_name("Sales_Reply_Analysis.updated-2.ipynb")
        self.assertTrue(second.is_file())
        self.assertEqual(nbformat.read(second, as_version=4).cells[0].source, "print(2)")
        self.assertEqual(self.path.read_bytes(), self.original)

    def test_exchange_returns_false_on_unsupported_platform(self):
        with mock.patch.object(run.sys, "platform", "win32"), \
                mock.patch.object(run.ctypes, "CDLL", side_effect=AssertionError("libc must not be loaded")):
            self.assertFalse(run._exchange(self.path, self.path))

    def test_exchange_treats_enotsup_as_unsupported(self):
        fake = mock.Mock()
        fake.renamex_np = mock.Mock(return_value=-1)
        with mock.patch.object(run.sys, "platform", "darwin"), \
                mock.patch.object(run.ctypes, "CDLL", return_value=fake), \
                mock.patch.object(run.ctypes, "get_errno", return_value=errno.ENOTSUP):
            self.assertFalse(run._exchange(self.path, self.path))

    def test_unavailable_exchange_writes_copy_and_keeps_original(self):
        updated = copy.deepcopy(self.notebook)
        updated.cells[0].source = "print(2)"
        with mock.patch.object(run, "_exchange", return_value=False):
            with self.assertRaises(SystemExit) as raised:
                run.save_submission(updated, self.original, path=self.path)
        self.assertIn("updated copy", str(raised.exception))
        self.assertEqual(self.path.read_bytes(), self.original)
        destination = self.path.with_name("Sales_Reply_Analysis.updated.ipynb")
        self.assertTrue(destination.is_file())
        self.assertEqual(nbformat.read(destination, as_version=4).cells[0].source, "print(2)")
        self.assertEqual(sorted(p.name for p in self.path.parent.iterdir()), [self.path.name, destination.name])

    def test_edit_during_execution_preserves_edit(self):
        edited = self.original + b"\n"
        self.path.write_bytes(edited)
        with self.assertRaises(SystemExit) as raised:
            run.save_submission(self.notebook, self.original, path=self.path)
        self.assertIn("changed during execution", str(raised.exception))
        self.assertEqual(self.path.read_bytes(), edited)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])


class MainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "submission" / "Sales_Reply_Analysis.ipynb"
        self.path.parent.mkdir()
        self.saved = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("print(1)")])
        self.saved.cells[0].outputs = [
            nbformat.v4.new_output("stream", name="stdout", text="Python 3.13.18 NumPy 2.5.5\nInput SHA256 abc\n")
        ]
        nbformat.write(self.saved, self.path)
        self.memo = self.path.with_name("Sales_Reply_Reward.pdf")
        self.memo.write_bytes(b"old PDF")
        renderer = mock.patch.object(run, "render_memo", return_value=b"old PDF")
        self.render = renderer.start()
        self.addCleanup(renderer.stop)

    def invoke(self, executed, *args):
        stream = io.StringIO()
        with mock.patch.object(run, "NOTEBOOK", self.path), \
                mock.patch.object(run, "execute", return_value=executed), \
                mock.patch.object(sys, "argv", ["run.py", *args]), redirect_stdout(stream):
            run.main()
        return stream.getvalue()

    def test_refresh_uses_executed_outputs_and_updates_both_files(self):
        executed = fake_notebook("fresh results")
        self.render.return_value = b"new PDF"
        for args in [(), ("--update",)]:
            with self.subTest(args=args):
                nbformat.write(self.saved, self.path)
                self.memo.write_bytes(b"old PDF")
                output = self.invoke(executed, *args)
                self.render.assert_called_with(executed.cells)
                self.assertEqual(nbformat.read(self.path, 4), executed)
                self.assertEqual(self.memo.read_bytes(), b"new PDF")
                self.assertIn(self.path.name, output)
                self.assertIn(self.memo.name, output)

    def test_pdf_write_error_restores_original_notebook(self):
        original = self.path.read_bytes()
        self.render.return_value = b"new PDF"
        with mock.patch.object(Path, "replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.invoke(fake_notebook("fresh results"))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.memo.read_bytes(), b"old PDF")

    def test_backup_stays_outside_submission(self):
        original = self.path.read_bytes()
        self.invoke(fake_notebook("fresh results"))
        backups = list((Path(self.temp.name) / ".submission-backups").iterdir())
        self.assertEqual([p.read_bytes() for p in backups], [original])
        self.assertEqual(set(self.path.parent.iterdir()), {self.path, self.memo})

    def test_memo_failure_keeps_both_originals(self):
        original = self.path.read_bytes()
        self.render.side_effect = ValueError("invalid results")
        with self.assertRaisesRegex(ValueError, "invalid results"):
            self.invoke(fake_notebook("fresh results"))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.memo.read_bytes(), b"old PDF")

    def test_check_detects_stale_pdf_without_writing(self):
        original = self.path.read_bytes()
        self.render.return_value = b"updated PDF"
        with self.assertRaisesRegex(SystemExit, "PDF"):
            self.invoke(self.saved, "--check")
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.memo.read_bytes(), b"old PDF")

    def test_pdf_edited_during_render_is_preserved(self):
        original = self.path.read_bytes()
        def edit(cells):
            self.memo.write_bytes(b"concurrent edit")
            return b"new PDF"
        self.render.side_effect = edit
        with self.assertRaisesRegex(SystemExit, "PDF changed"):
            self.invoke(fake_notebook("fresh results"))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.memo.read_bytes(), b"concurrent edit")

    def test_identical_refresh_leaves_no_temporary_files(self):
        self.invoke(self.saved)
        self.assertEqual(set(self.path.parent.iterdir()), {self.path, self.memo})

    def test_refresh_recreates_missing_pdf(self):
        self.memo.unlink()
        self.invoke(self.saved)
        self.assertEqual(self.memo.read_bytes(), b"old PDF")

    def test_main_fails_on_mismatched_outputs(self):
        executed = copy.deepcopy(self.saved)
        executed.cells[0].outputs = [
            nbformat.v4.new_output("stream", name="stdout", text="Python 3.13.18 NumPy 2.5.5\nInput SHA256 def\n")
        ]
        with mock.patch.object(run, "NOTEBOOK", self.path), \
                mock.patch.object(run, "execute", return_value=executed), \
                mock.patch.object(sys, "argv", ["run.py", "--check"]):
            with self.assertRaises(SystemExit) as raised:
                run.main()
        self.assertIn("code cell(s): [1]", str(raised.exception))

    def test_main_reports_version_drift_without_failing(self):
        executed = copy.deepcopy(self.saved)
        executed.cells[0].outputs = [
            nbformat.v4.new_output("stream", name="stdout", text="Python 3.13.17 NumPy 2.5.5\nInput SHA256 abc\n")
        ]
        before = self.path.read_bytes()
        stream = io.StringIO()
        with mock.patch.object(run, "NOTEBOOK", self.path), \
                mock.patch.object(run, "execute", return_value=executed), \
                mock.patch.object(sys, "argv", ["run.py", "--check"]), redirect_stdout(stream):
            run.main()
        self.assertIn("Interpreter version drift reported at code cell(s): [1]", stream.getvalue())
        self.assertIn("Outputs match the saved notebook", stream.getvalue())
        self.assertEqual(self.path.read_bytes(), before)

    def test_default_update_fails_if_notebook_saved_during_execution(self):
        edited = self.path.read_bytes() + b"\n"

        def edit_during_execution(notebook):
            self.path.write_bytes(edited)
            return notebook

        with mock.patch.object(run, "NOTEBOOK", self.path), \
                mock.patch.object(run, "execute", side_effect=edit_during_execution), \
                mock.patch.object(sys, "argv", ["run.py"]):
            with self.assertRaises(SystemExit) as raised:
                run.main()
        self.assertIn("changed during execution", str(raised.exception))

    def test_failed_update_preserves_concurrent_edit(self):
        edited = self.path.read_bytes() + b"\n"

        def edit_during_execution(notebook):
            self.path.write_bytes(edited)
            return notebook

        with mock.patch.object(run, "NOTEBOOK", self.path), \
                mock.patch.object(run, "execute", side_effect=edit_during_execution), \
                mock.patch.object(sys, "argv", ["run.py", "--update"]):
            with self.assertRaises(SystemExit) as raised:
                run.main()
        self.assertIn("changed during execution", str(raised.exception))
        self.assertEqual(self.path.read_bytes(), edited)


class MemoTests(unittest.TestCase):
    def test_saved_results_render_the_submitted_pdf(self):
        notebook = nbformat.read(run.NOTEBOOK, as_version=4)
        memo = run.NOTEBOOK.with_name("Sales_Reply_Reward.pdf")
        self.assertEqual(run.render_memo(notebook.cells), memo.read_bytes())

    def test_missing_results_block_a_stale_memo(self):
        with self.assertRaisesRegex(ValueError, "Review the memo"):
            run.render_memo([])


if __name__ == "__main__":
    unittest.main()
