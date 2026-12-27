"""personal-skills/tmux-status-bar/propose.sh: which lines of ~/.tmux.conf it replaces, and which it leaves."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "personal-skills" / "tmux-status-bar" / "propose.sh"

# The form of the live file: other programs' lines stand inside the block.
MIXED = """\
# Must stay first.
run-shell ~/.tmux/scripts/restore_on_start.sh
set -g mouse on

# --- Status Bar (old) ---
set -g status on
set -g status-style 'bg=red'

set -g status-right "#(/p/tmux-continuum/scripts/continuum_save.sh)#(~/.tmux/scripts/status_info.sh) "
# prefix a opens the sessions that wait
bind-key a run-shell -C "display-popup"
set -ag status-right " #(count)"

setw -g window-status-format ' old '

# plugins
run-shell ~/.tmux/plugins/tmux-continuum/continuum.tmux
"""


class ProposeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.out = Path(tmp.name) / "home", Path(tmp.name) / "out"
        self.home.mkdir()

    def propose(self, conf=None, code=0):
        if conf is not None:
            (self.home / ".tmux.conf").write_text(conf)
        done = subprocess.run(["sh", str(SCRIPT), str(self.out)], env={"HOME": str(self.home), "PATH": os.environ["PATH"]},
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stderr)
        self.said = done.stdout + done.stderr
        return (self.out / "tmux.conf").read_text() if code == 0 else None

    def test_without_a_file_the_block_stands_alone(self):
        new = self.propose()
        self.assertTrue(new.startswith("# --- Status Bar"))
        self.assertIn("status_info.sh #{q:pane_current_path})", new)

    def test_lines_of_other_programs_inside_the_block_stay(self):
        new = self.propose(MIXED)
        for line in ("# prefix a opens the sessions that wait", 'bind-key a run-shell -C "display-popup"',
                     'set -ag status-right " #(count)"', "set -g mouse on"):
            self.assertEqual(new.count(line + "\n"), 1, line)
        self.assertGreater(new.index("set -ag status-right"), new.index("set -g status-right "))
        self.assertNotIn("bg=red", new)
        self.assertNotIn("' old '", new)

    def test_the_call_that_saves_the_sessions_stays(self):
        self.assertIn('status-right "#(/p/tmux-continuum/scripts/continuum_save.sh)#[fg=#F2C94C]📂', self.propose(MIXED))

    def test_a_second_run_changes_nothing(self):
        once = self.propose(MIXED)
        self.assertEqual(self.propose(once), once)

    def test_options_the_block_does_not_set_stay(self):
        kept = "set -g status-keys vi\nset -g status-position top\nset -g status-interval 5\n"
        self.assertTrue(self.propose(kept + "set-option -g status-style bg=red\nset -g @x 'status-left'\n").startswith(kept))

    def test_a_setting_over_several_lines_goes_whole(self):
        self.assertNotIn("second half", self.propose('set -g status-left "one \\\nsecond half"\nset -g mouse on\n'))

    def test_without_an_old_block_it_goes_before_the_plugins(self):
        new = self.propose("run-shell ~/first.sh\nset -g mouse on\nrun '~/.tmux/plugins/tpm/tpm'\n")
        self.assertLess(new.index("first.sh"), new.index("# --- Status Bar"))
        self.assertLess(new.index("window-status-format"), new.index("plugins/tpm"))
        self.assertTrue(self.propose("set -g mouse on").startswith("set -g mouse on\n# --- Status Bar"))

    def test_the_bar_of_walter_worker_is_left_alone(self):
        self.propose("# >>> walter-worker tmux >>>\nsource-file -q x\n# <<< walter-worker tmux <<<\n", code=3)
        self.assertIn("walter-worker", self.said)
        self.assertFalse(self.out.exists())

    def test_the_path_script(self):
        self.propose()
        for path, shown in ((str(self.home), "~"), (f"{self.home}/a b", "~/a b"), (f"{self.home}2", f"{self.home}2"),
                            ("/usr", "/usr"), ("", "~")):
            said = subprocess.run(["sh", str(self.out / "status_info.sh"), path], env={"HOME": str(self.home)},
                                  capture_output=True, text=True).stdout
            self.assertEqual(said, shown + "\n")

    @unittest.skipUnless(shutil.which("tmux"), "tmux is not installed")
    def test_tmux_reads_the_file(self):
        self.propose(MIXED.replace("run-shell", "# run-shell").replace('"display-popup"', '"display-message x"'))
        tmux = ["tmux", "-S", str(self.home / "s")]
        env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "LANG": "C.UTF-8"}
        self.addCleanup(subprocess.run, [*tmux, "kill-server"], env=env, capture_output=True)
        done = subprocess.run([*tmux, "-f", "/dev/null", "new-session", "-d", ";", "source-file", str(self.out / "tmux.conf")],
                              env=env, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        right = subprocess.run([*tmux, "show", "-gv", "status-right"], env=env, capture_output=True, text=True).stdout
        self.assertTrue(right.rstrip("\n").endswith("#(count)"), right)


if __name__ == "__main__":
    unittest.main()
