# Sunshine gamescope session

A local Arch package for one controller-only TV gaming session alongside an
independent i3 desktop. Uses a spare AMD DRM connector with a packaged 4K EDID,
nested gamescope, X11 capture and VA-API. All custom runtime logic is Python;
PipeWire configuration and WirePlumber's normal linking policy handle audio.

## Install and configure

Build with `makepkg`, install the resulting package with `pacman -U`.
Installation does not enable services, edit home configuration or restart audio.

1. Configure `/etc/sunshine-gamescope-session.toml` with the GPU PCI address and
   unused kernel DP connector. The packaged defaults describe the tested machine.
   Enable `sunshine-gamescope-display.service`. It runs before the graphical login.
   Do not enable it while a different override owns that connector.
2. Copy the example `user.toml` from `/usr/share/sunshine-gamescope-session/examples`
   to `~/.config/sunshine-gamescope-session/config.toml`. Adjust Xorg connector names
   and Steam home/root. `steam_command` is an argument array, not shell code.
3. Include the example `i3.conf` in i3. If changing the workspace/output in the
   user configuration, change those two declarations in a user-owned copy too.
   The example assigns gamescope windows to `TV: streaming` and disables pointer
   warping. Reload i3; do not restart it. Pin Polybar to the physical monitor and
   enable `pin-workspaces = true`, `show-urgent = false` in its i3 module.
4. Use Nitrogen to save the wallpaper separately on each head, rather than
   spanning both monitors. `prepare` refreshes saved backgrounds after layout
   changes. Nitrogen is optional and the package does not select a wallpaper.
5. Copy the example `sunshine-prepare.conf` into the Sunshine user service's
   drop-in directory. Run `systemctl --user daemon-reload`.
6. Merge the example application into Sunshine's apps.json. Use only the Big
   Picture entry for this configuration. Preserve pairing and authentication files.
   Set capture=x11, encoder=vaapi, output_name to the virtual Xorg output,
   controller=enabled, gamepad=x360, keyboard=disabled and mouse=disabled.
   Leave audio_sink and virtual_sink unset. Existing screensaver/notification
   prep commands can remain, but remove older display/audio/Steam helpers.
7. In Moonlight, ENABLE “play audio on host”, select stereo audio and 3840x2160
   at 60 FPS. This setting plus an empty Sunshine audio_sink avoids default-output
   switching; PipeWire redirects Sunshine capture to the game sink instead.
   Without that client setting Sunshine can still change the desktop default.
8. Restart PipeWire/PipeWire-Pulse/WirePlumber with streams closed to load their
   new configuration, then restart Sunshine. Set the physical speakers as the
   desktop default once. Do not select Sunshine Games as the desktop default.

The package requires the tested system's X11/i3 and PulseAudio-compatible Steam
path. Native PipeWire streams get explicit inherited target properties too.
Surround sound, HDR, multiple independent Steam instances, Flatpak Steam, and
headsets/microphone forwarding are not provided.

## Operation

`sunshine-gamescope-session start` starts or reuses the systemd user supervisor.
The nested display becomes ready before Steam starts. Press a controller button
on the TV if wallpaper is initially shown: Moonlight may not create its controller
until the first input, and Steam previously missed controllers added later.

Desktop Steam closes gracefully before the handoff. An existing game blocks
handoff. Steam started by this session inherits its audio target; unrelated
applications retain normal routing. There is no audio routing poller.

Disconnect allows resume. Quit Session invokes `release`: idle Steam closes;
a running game is kept alive with its pointer boundary and isolated audio.
Launch the Big Picture entry again to clear the pending release and return to
the same session. After the game exits, a pending release closes Steam. The
supervisor restores desktop Steam only if it was initially open, in a separate
systemd unit without streaming environment variables. Shutdown never force-kills
Steam or a game. On logout/reboot the desktop session itself still ends normally.

Picom is never stopped. The virtual display stays at the left of the physical
monitor with a 64-pixel gap to avoid Sunshine's X11 cursor-clipping bug. The
pointer guard tracks physical output geometry while the session is active.

`status` prints lifecycle state and running Steam game IDs; logs are in
`journalctl --user -u sunshine-gamescope-session.service` and Sunshine's journal.
A shutdown timeout retains the surviving session. Close the game/Steam normally
and inspect the journal before retrying. Stale process identities never authorize
closing a replacement process. The guard cannot survive a SIGKILL of its process.

## Audio policy

The package creates a permanent `sunshine-games` stereo null sink at 48 kHz.
Pulse playback tagged `sunshine.session=tv` is pinned there. Sunshine's capture
stream is pinned to its monitor with `node.dont-move` and `node.dont-fallback`.
The native PipeWire client configuration has the equivalent playback rule.
Desktop streams are not reclassified using names or Steam game IDs.

The 512/48000 latency is a stream request, not a system-wide forced quantum.
An old fixed quantum override must be removed separately if present. Audio
services must reload for server configuration changes. If the sink is missing,
tagged streams must remain unlinked, never fall back to physical desktop capture.
After audio service restarts, clients may require reconnection; verify links.

## Root display ownership and uninstall

`display-enable`/`display-disable` run as root and read only the root-owned /etc
configuration and packaged EDID. No user config or commands are executed. The
marker in `/run/sunshine-gamescope-session` identifies the override this package
created; matching repeated enables are safe. Existing connected/overridden
connectors without that marker are refused. Failed initial setup rolls back.

There is deliberately no ExecStop disabling the connector: stopping or upgrading
a unit must not remove a display that Xorg is still using. To uninstall:

1. Exit games, quit streaming, and wait for the user session unit to finish.
2. Remove the Sunshine entry/drop-in and i3 include; reload those configurations.
3. Disable the virtual Xorg output with xrandr, restore physical coordinates and
   reapply the per-monitor wallpaper. Then run root `display-disable`.
4. Disable the system service, remove the package, reload systemd and restart audio
   with streams closed. If a safe live display reset is unavailable, disable the
   service and reboot instead; the kernel override does not survive reboot.

Package removal does not delete user configuration, Steam preferences, games or
Sunshine pairing. Arch may retain modified root configuration as .pacsave.
The EDID's upstream MIT attribution is installed separately from the program's
MIT license. All software assets are owned by pacman, with none under /usr/local.
