import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader('session', str(ROOT / 'sunshine-gamescope-session'))
spec = importlib.util.spec_from_loader(loader.name, loader)
m = importlib.util.module_from_spec(spec)
loader.exec_module(m)


class SessionTests(unittest.TestCase):
    def test_edid_valid_and_corrupt(self):
        blob = (ROOT / 'sunshine-4k60.bin').read_bytes()
        m.validate_edid(blob)
        for invalid in (b'', blob[:-1], blob[:30] + bytes([blob[30] ^ 1]) + blob[31:]):
            with self.assertRaises(RuntimeError): m.validate_edid(invalid)

    def test_nonzero_game_ids_only_and_nested_filter(self):
        procs = [(1,'steam',{b'SteamAppId':b'0'}), (2,'game',{b'SteamAppId':b'553420', b'SUNSHINE_GAMESCOPE_SESSION':b'1'}), (3,'game',{b'STEAM_COMPAT_APP_ID':b'123'})]
        with patch.object(m,'processes',return_value=iter(procs)):
            self.assertEqual(m.games(), ['123','553420'])
        with patch.object(m,'processes',return_value=iter(procs)):
            self.assertEqual(m.games(True), ['553420'])

    def test_game_blocks_shutdown_before_any_command(self):
        with patch.object(m,'games',return_value=['553420']), patch.object(m.subprocess,'run') as command:
            with self.assertRaises(RuntimeError): m.stop_steam({})
            command.assert_not_called()

    def test_pid_reuse_does_not_shutdown_new_process(self):
        with tempfile.TemporaryDirectory() as directory:
            helper = Path(directory) / 'ubuntu12_32/steam-runtime/amd64/usr/bin/steam-runtime-steam-remote'
            helper.parent.mkdir(parents=True); helper.touch()
            with patch.object(m,'no_games'), patch.object(m,'steam_pids',return_value={100:'old'}), patch.object(m,'identity',return_value='new'), patch.object(m.subprocess,'run') as command:
                m.stop_steam({'steam_root':directory,'steam_home':directory})
                command.assert_not_called()

    def test_shutdown_helper_missing_fails_without_starting_steam(self):
        with patch.object(m,'no_games'), patch.object(m,'steam_pids',return_value={100:'old'}), patch.object(m.subprocess,'run') as command:
            with self.assertRaises(RuntimeError): m.stop_steam({'steam_root':'/nonexistent'})
            command.assert_not_called()

    def test_focus_keeps_current_pc_workspace(self):
        ws=[{'name':'3: code','output':'HDMI-A-0','focused':True,'visible':True}, {'name':'1: web','output':'HDMI-A-0','focused':False,'visible':False}]
        with patch.object(m,'run',return_value=json.dumps(ws)), patch.object(m,'ipc') as command:
            m.focus_pc({'physical_output':'HDMI-A-0'},'1: web')
            command.assert_called_once_with('workspace --no-auto-back-and-forth "3: code"')

    def test_restore_is_separate_service_without_stream_environment(self):
        with patch.object(m,'run') as command:
            m.restore_desktop_steam({'steam_home':'/home/test','steam_command':['/usr/bin/steam']})
            args=command.call_args.args
            self.assertEqual(args[:2], ('systemd-run','--user'))
            self.assertIn('--unit=sunshine-gamescope-session-desktop',args)
            self.assertIn('PULSE_SINK',args)
            self.assertIn('PIPEWIRE_PROPS',args)
            self.assertEqual(args[-2:],('/usr/bin/steam','-silent'))

    def test_atomic_state_is_private(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'state.json';m.atomic_json(p,{'ready':True})
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            self.assertEqual(json.loads(p.read_text()),{'ready':True})


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name)
        self.sys=self.base/'sys/class/drm/card1-DP-1';self.sys.mkdir(parents=True)
        dev=self.base/'pci/0000:0c:00.0';dev.mkdir(parents=True)
        card=self.sys.parent/'card1';card.mkdir();(card/'device').symlink_to(dev)
        self.debug=self.base/'sys/kernel/debug/dri/0000:0c:00.0/DP-1';self.debug.mkdir(parents=True)
        (self.debug/'edid_override').write_bytes(b'');(self.debug/'force').write_text('unspecified')
        (self.sys/'status').write_text('disconnected');(self.sys/'modes').write_text('3840x2160\n')
        (self.base/'etc').mkdir();(self.base/'etc/sunshine-gamescope-session.toml').write_text('pci="0000:0c:00.0"\nconnector="DP-1"\n')
        (self.base/'run').mkdir()
        original_stat=Path.stat
        def root_stat(path, *args, **kwargs):
            values=list(original_stat(path,*args,**kwargs));values[4]=0
            return os.stat_result(values)
        def mapped(*args):
            p=Path(*args)
            if p.is_absolute() and str(p).startswith(('/etc','/run','/sys')):
                return self.base/str(p).lstrip('/')
            return p
        def commands(*args,**kwargs):
            if 'trigger' in args:
                override=(self.debug/'edid_override').read_bytes()
                (self.sys/'status').write_text('disconnected' if override==b'reset' else 'connected')
            return ''
        self.patches=[patch.object(m,'Path',side_effect=mapped),patch.object(m,'DATA',ROOT),patch.object(m.os,'geteuid',return_value=0),patch.object(Path,'stat',root_stat),patch.object(m,'run',side_effect=commands)]
        for p in self.patches:p.start()

    def tearDown(self):
        for p in reversed(self.patches):p.stop()
        self.tmp.cleanup()

    def test_enable_idempotent_and_disable_owned(self):
        with patch.object(m,'config',side_effect=AssertionError('root read user config')):
            m.display('enable');m.display('enable')
            self.assertEqual((self.debug/'edid_override').read_bytes(),(ROOT/'sunshine-4k60.bin').read_bytes())
            m.display('disable')
            self.assertEqual((self.debug/'edid_override').read_bytes(),b'reset')
            self.assertFalse((self.base/'run/sunshine-gamescope-session/display.json').exists())

    def test_connected_or_overridden_connector_is_refused(self):
        (self.sys/'status').write_text('connected')
        with self.assertRaises(RuntimeError):m.display('enable')
        (self.sys/'status').write_text('disconnected');(self.debug/'edid_override').write_bytes(b'unrelated')
        with self.assertRaises(RuntimeError):m.display('enable')
        self.assertEqual((self.debug/'edid_override').read_bytes(),b'unrelated')

    def test_unowned_disable_is_refused(self):
        with self.assertRaises(RuntimeError):m.display('disable')
        self.assertEqual((self.debug/'edid_override').read_bytes(),b'')

    def test_failed_modes_check_rolls_back(self):
        (self.sys/'modes').write_text('1920x1080\n')
        with self.assertRaises(RuntimeError):m.display('enable')
        self.assertEqual((self.debug/'edid_override').read_bytes(),b'reset')
        self.assertEqual((self.sys/'status').read_text(),'disconnected')
        self.assertFalse((self.base/'run/sunshine-gamescope-session/display.json').exists())

    def test_changed_override_is_not_removed(self):
        m.display('enable');(self.debug/'edid_override').write_bytes(b'someone else changed it')
        with self.assertRaises(RuntimeError):m.display('disable')
        self.assertEqual((self.debug/'edid_override').read_bytes(),b'someone else changed it')


if __name__ == '__main__':unittest.main()
