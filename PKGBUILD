# Maintainer: Jordan Cannon <LiteracyFanatic@gmail.com>
pkgname=sunshine-gamescope-session
pkgver=0.1.0
pkgrel=3
pkgdesc='Controller-only Steam gamescope sessions alongside an independent i3 desktop'
url='https://github.com/LiteracyFanatic/sunshine-gamescope-session'
arch=('any')
license=('MIT')
depends=('python' 'gamescope' 'sunshine' 'steam' 'i3-wm' 'xorg-xrandr' 'libx11' 'libxfixes' 'pipewire' 'pipewire-pulse' 'wireplumber' 'systemd' 'kmod')
optdepends=('nitrogen: refresh saved per-monitor wallpaper after display layout changes' 'polybar: hide the TV workspace from the PC bar')
backup=('etc/sunshine-gamescope-session.toml')
source=('sunshine-gamescope-session' 'sunshine-gamescope-display.service' 'sunshine-gamescope-session.service' 'root.toml' 'user.toml' '70-sunshine-games-sink.conf' '70-sunshine-games-streams.conf' '70-sunshine-games-client.conf' 'i3.conf' 'sunshine-prepare.conf' 'sunshine-app.json' 'sunshine-4k60.bin' 'EDID-LICENSE.txt' 'LICENSE' 'README.md' 'test_session.py')
sha256sums=('7567c0c2964dda5e6fade5010a980e28276e49acb39925b386ee48f57e4282da'
            'e72155f52feec1fcff4fb5ab995c2795663f5cdbbd805fb4eefe645177ec08ed'
            '59be5e784808b65b05cd2f339b0f70a4efe3a291b83ff5732f7f8554b894e378'
            'e116346d6b09fd14b8350b50f3ef5ac45c992eb1e24499d9fc580dcf4369d11e'
            'd346dc7e15462f864dc0e2b03ccd0336b95816e4d857d732568db7ee54e70310'
            '274318d709f3603a094038a97718bfc9986167032c8c37f0de15734f34dfd618'
            'aa7711f77fd68aceafb265900fadd74db416455a7ef73cca98c50dc667ba780a'
            '9d2c895289b8bb58464ab75f7ebb72b357aede1f86b0d8baa80fd0048add522a'
            '898d8948a301efc1d99206d8cd9fe5d88eff496201f043ee5ee5f7255cf7e1cc'
            'd863fec3f22083b2ec5923f30ce4b5ba9b25a285efedd7cfeda5e534b830ab69'
            '16b19c84e365c5c28ae4aeb0de8b824272b930144420765f3d59fa4a20ff6653'
            'a621888c99323fbd4d742a109d8f29b60e564d6ee28b53eefe5a02743b4bb996'
            '1192c5bbd2e9bde36bc11499b7b379b0149e0ba297b53347b61438893cc36870'
            '01ceb4c7efc3d59213e0ff903c652aa970a852cc1140c2481347721c8cddbae6'
            'd208a0d12828c13ecc5f350a42b0b0b32f2fba6f1c32b7c441e44b262bdd5953'
            'ea38c998beea85d9bda4328fd153d67f0586ccd227627736f2c618fcc8ec917e')

check() {
    python -m unittest discover -s "$srcdir" -p test_session.py
}

package() {
    install -Dm755 sunshine-gamescope-session "$pkgdir/usr/bin/sunshine-gamescope-session"
    install -Dm644 root.toml "$pkgdir/etc/sunshine-gamescope-session.toml"
    install -Dm644 sunshine-gamescope-display.service "$pkgdir/usr/lib/systemd/system/sunshine-gamescope-display.service"
    install -Dm644 sunshine-gamescope-session.service "$pkgdir/usr/lib/systemd/user/sunshine-gamescope-session.service"
    install -Dm644 70-sunshine-games-sink.conf "$pkgdir/usr/share/pipewire/pipewire.conf.d/70-sunshine-games-sink.conf"
    install -Dm644 70-sunshine-games-streams.conf "$pkgdir/usr/share/pipewire/pipewire-pulse.conf.d/70-sunshine-games-streams.conf"
    install -Dm644 70-sunshine-games-client.conf "$pkgdir/usr/share/pipewire/client.conf.d/70-sunshine-games-client.conf"
    install -Dm644 sunshine-4k60.bin "$pkgdir/usr/share/$pkgname/sunshine-4k60.bin"
    for file in user.toml i3.conf sunshine-prepare.conf sunshine-app.json; do
        install -Dm644 "$file" "$pkgdir/usr/share/$pkgname/examples/$file"
    done
    install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
    install -Dm644 EDID-LICENSE.txt "$pkgdir/usr/share/licenses/$pkgname/EDID-LICENSE.txt"
}
