# Cuphead 4 Players · PS4 EU

**v1.04.1** · Local co-op for up to four controllers · European PS4 edition `CUSA20469` · 01.04 + The Delicious Last Course

[Gallery](#gallery) · [Controls](#controls) · [Verified play](#verified-play) · [Build on Windows](#build-on-windows) · [Build on Linux](#build-on-linux) · [Input hashes](#required-backups) · [Español](#español) · [Roadmap](#roadmap)

Choose Cuphead or Mugman as the lead player. A third or fourth player can join on the map or during a mission, even when the second slot is empty. Ms. Chalice and Golden Ms. Chalice have separate controls, health bars, cards and pause portraits. In flight, look for the yellow and green planes.

**Source only.** This unofficial project builds an update locally from your matching backups. Keep the generated package private because it contains game data. The release includes the source, instructions and gameplay screenshots.

> **Already downloaded v1.04.1?** The tag and history were replaced after gameplay testing. Download the source again into a fresh folder. The updated module hash starts with `d046bb9f`. The earlier build starts with `9023d7a7`. The underlying game still reports 01.04.

## Controls

Connect each controller to a separate local user before launch. Try a ground stage with P1 and P4 first. Add P3 and P2 in either order.

| Player | In a standard mission | Health and cards |
| --- | --- | --- |
| P1 | Cuphead or Mugman | Lower left |
| P2 | The other original character | Lower right |
| P3 | Ms. Chalice | Upper left |
| P4 | Golden Ms. Chalice, green plane in flight | Upper right |

- **Join.** P2 follows the original prompts. Press X on P3 or P4 to join directly. Release X before interacting. First entry uses starting health. Rejoining after removal in the same attempt gives 1 HP.
- **Pause.** Use OPTIONS on an active controller. During a mission, P1 can select P3 with Left or P4 with Right, without holding a modifier. Wait for the removal prompt under the portrait. Confirm with X or cancel with Circle. The native P2 removal leaves the other slots active.
- **Loadouts.** In a paused ground mission, hold R1 or Lock on P3 or P4. Left cycles the main weapon, Right the secondary, Up the super and Down resets the choices. The portrait label temporarily shows the selection. The two shop panels also support previews. Purchases and saved inventories still use the original two slots.
- **Rescue.** As Chalice, dash through the pink heart on a rising ghost. Try this with just one survivor.

## Gallery

These gameplay captures follow the route from Elder Kettle's House through the islands and then the DLC. They come from several test builds on PS5 Pro. Select an image to open the full PNG.

| 01 · Elder Kettle's House | 02 · The Tutorial |
| --- | --- |
| ![All four players in the house with the original room costumes](screenshots/elder-kettle.png) | ![Four players in the opening tutorial](screenshots/tutorial.png) |
| **03 · Inkwell Isle One** | **04 · Forest Follies** |
| ![Four characters outside Porkrind's shop](screenshots/inkwell-isle.png) | ![Four distinct ground starting positions](screenshots/forest-follies.png) |
| **05 · Fiery Frolic** · Grim Matchstick | **06 · Honeycomb Herald** · Rumor Honeybottoms |
| ![Each player starts on a separate cloud](screenshots/grim-matchstick.png) | ![The fourth player starts above the first in the hive](screenshots/rumor-honeybottoms.png) |
| **07 · High Seas Hi-Jinx!** · Cala Maria | **08 · Railroad Wrath** · Phantom Express |
| ![Four planes facing Cala Maria in different colors](screenshots/cala-maria.png) | ![The full party fits on the moving cart](screenshots/phantom-express.png) |

**09 · Doggone Dogfight** · The Howling Aces · The Delicious Last Course

![Four passengers spaced across the biplane wing](screenshots/howling-aces.png)

## Verified play

| Where | Observed on PS5 Pro during development |
| --- | --- |
| Inkwell Isle One | Join in P4, P3, P2 order. Move independently. The camera uses the group center. Interact with the correct X marker, finish NPC dialogue, confirm a mission and check names and portraits in pause. |
| Forest Follies | P1, P3 and P4 without P2, four independent controls, separate meters, late joins, P2 removal, retry from pause and after defeat, and Mugman as P1. P3 and P4 can collect coins. |
| Botanic Panic! · The Root Pack | Ms. Chalice appeared during the potato fight. Full four-player coverage remains to be tested. |
| High Seas Hi-Jinx! · Cala Maria | Four independent aircraft, distinct colors and meters, separate starts and P2 removal. A single earlier crash on entry did not recur in later tests. |
| Fiery Frolic, Honeycomb Herald, Railroad Wrath and Doggone Dogfight | Opening positions on clouds, hive ledges, the cart and the moving wing. These checks cover the entrances. |
| Elder Kettle's House, The Tutorial and the mausoleum | Four actors with the room's original character restrictions. In the mausoleum a ghost reaching the urn ends the attempt even if players have health left. |
| Rescue and menus | Both Chalice players revived teammates. Parry effects returned. Extra controllers navigated nested options and exited the shop. |

## Required backups

The build checks the **whole file** of each input. File names may differ. All three hashes must match. The supported set uses the original EU base, the full 01.04 update and the DLC. Skip 01.01 and all earlier mod builds. Other regional releases, alternative fixes, repacks and 01.05 are unsupported.

| Input · Archivo | Version | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| EU base · Juego base | 01.00 | 3,751,018,496 | `ba60ebad96c212510e4aaa83e74bded7a370adce16ae3f89e920a8261d187af9` |
| EU update · Actualización | 01.04 | 247,595,008 | `53b3929612346e62a75574d79fe5c809458a89a22d04c8f3ef912ce038ce7a84` |
| The Delicious Last Course | 01.00 | 1,754,005,504 | `f5033afee99cfd8c1f2779afa9110428eabb3f65118dd18b5e87743a5bd1005a` |

- Game content ID `EP8254-CUSA20469_00-CUPHEAD000000000`
- DLC content ID `EP8254-CUSA20469_00-CUPHEADDLC000000`

## Build on Windows

1. Download the [v1.04.1 source](https://github.com/NotUncleBob/cuphead-4players-mod-ps4/releases/tag/v1.04.1) and extract it to a new directory. Keep the three backups outside the repository.
2. Install PowerShell 7.4+, Python 3.11+, Node.js and LLVM including **clang** and **ld.lld**. Put the executables on PATH. The tested setup used PowerShell 7.7, Python 3.12.14, Pillow 13.0.0, Node 26.13.0 and LLVM 23.1.4 on Windows x64.
3. Download and unpack [LibOrbisPkg at revision 223b1a2](https://github.com/thamrx/LibOrbisPkg/tree/223b1a2a6640bd7385c6ee264e401b94972da7b8) separately. Pass the root containing both `LibOrbisPkg` and `LibOrbisPkgTests`. The script compiles this dependency from source. Use the pinned revision.
4. Open PowerShell 7 in the mod directory. Replace the example paths and short names below with your own. Choose an unused output path. Allow several GB of temporary space.

```powershell
python -m pip install Pillow==13.0.0
Get-Command python, node, clang, ld.lld
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\Cuphead\base.pkg','D:\Cuphead\update.pkg','D:\Cuphead\dlc.pkg'

pwsh -NoProfile -File .\build.ps1 `
  -Base 'D:\Cuphead\base.pkg' `
  -Update 'D:\Cuphead\update.pkg' `
  -Dlc 'D:\Cuphead\dlc.pkg' `
  -LibOrbisPkg 'D:\Tools\LibOrbisPkg-223b1a2a6640bd7385c6ee264e401b94972da7b8' `
  -Output 'D:\Cuphead\1.04.1.pkg'
```

If you use a virtual environment, pass its full `python.exe` path with `-Python`. Always start a fresh `pwsh` process. The build reads the inputs locally, checks their hashes, assembles the mod, builds the player data, pause UI and private P4 flight sheet, then validates and rereads the result. It removes its temporary build directory. It does not contact your console.

## Build on Linux

Verified on **Nobara 44, x86-64** with Bash, PowerShell 7.7.0 for Linux, Python 3.14.10, Pillow 13.0.0, Node.js 22.22.3 and LLVM 23.1.4. Use the same `build.ps1` as on Windows. PowerShell compiles the pinned C# dependency locally.

Start with the [v1.04.1 source ZIP](https://github.com/NotUncleBob/cuphead-4players-mod-ps4/releases/tag/v1.04.1). Extract it and open Bash in the directory containing `build.ps1`. Have Python 3.11+ with `venv`, Node.js 22, Git, curl, tar, xz, binutils, coreutils and ICU installed. Keep several GB free for temporary files and the output. The following steps use a new private directory for the toolchain. Run all three blocks in the **same Bash session**.

### 1. Prepare the tools

The commands below use the [PowerShell package for Linux](https://learn.microsoft.com/en-us/powershell/scripting/install/install-ubuntu) and the [LLVM 23.1.4 Linux archive](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261020). They unpack both locally without root access. The compiler version matters. LLVM 18 produced a different module in testing.

```bash
set -euo pipefail
test -f ./build.ps1
node --version
python3 --version
tools=$(mktemp -d "$HOME/cuphead-tools.XXXXXXXX")
printf 'Tool directory: %s\n' "$tools"
mkdir "$tools/pwsh" "$tools/llvm"
python3 -m venv "$tools/venv"
"$tools/venv/bin/python" -m pip install --only-binary=:all: Pillow==13.0.0

curl -fL https://packages.microsoft.com/ubuntu/24.04/prod/pool/main/p/powershell/powershell_7.7.0-1.deb_amd64.deb \
  -o "$tools/powershell.deb"
echo "becb565095ba0569e1b6d18055ce1114a426523145e6e5ac856928f6b9b013c4  $tools/powershell.deb" | sha256sum -c -
ar p "$tools/powershell.deb" data.tar.xz | \
  tar -xJf - --strip-components=5 -C "$tools/pwsh" ./opt/microsoft/powershell/7

curl -fL https://github.com/mstorsjo/llvm-mingw/releases/download/20261020/llvm-mingw-20261020-ucrt-ubuntu-22.04-x86_64.tar.xz \
  -o "$tools/llvm.tar.xz"
echo "55064b60b991a1e1e8090b8c2f84e82b22cfe5903d12c159d65064cf5e8ae335  $tools/llvm.tar.xz" | sha256sum -c -
tar -xf "$tools/llvm.tar.xz" --strip-components=1 -C "$tools/llvm"
export PATH="$tools/pwsh:$tools/llvm/bin:$tools/venv/bin:$PATH"
pwsh --version
clang --version
ld.lld --version
```

### 2. Get the pinned library and check your backups

Use the three [matching EU backups](#required-backups). Change the three paths below to the locations of your own files. Keep the case of each filename.

```bash
revision=223b1a2a6640bd7385c6ee264e401b94972da7b8
git init -q "$tools/LibOrbisPkg"
git -C "$tools/LibOrbisPkg" fetch --depth=1 https://github.com/thamrx/LibOrbisPkg.git "$revision"
git -C "$tools/LibOrbisPkg" checkout --detach FETCH_HEAD
test "$(git -C "$tools/LibOrbisPkg" rev-parse HEAD)" = "$revision"

base="$HOME/Cuphead/base.pkg"
update="$HOME/Cuphead/update.pkg"
dlc="$HOME/Cuphead/dlc.pkg"
sha256sum "$base" "$update" "$dlc"
```

### 3. Build and verify

Choose an unused output path. The script checks all three input hashes before building. A successful run reports `Results: Ok 35` and `Recovered files 227; game files 225`. The last command should report a matching checksum for the complete package (`OK` in English, `La suma coincide` in Spanish).

```bash
output="$HOME/Cuphead/1.04.1.pkg"
pwsh -NoLogo -NoProfile -File ./build.ps1 \
  -Base "$base" -Update "$update" -Dlc "$dlc" \
  -LibOrbisPkg "$tools/LibOrbisPkg" \
  -Python "$tools/venv/bin/python" -Output "$output"
echo "17651b7e8ef29d28eca5efe6b237e6cf5e9e383162605596e6b8c7e90cf8b73d  $output" | sha256sum -c -
```

The tool directory printed in step 1 can be reused. If you open another shell, set `tools` to that path, restore the `PATH` line and set the three input paths again. The script removes its own temporary build directory.

## Verify your result

The verified build reported **35 checks passed**, **227 files read back** and **225 Media files**. All 227 internal files matched the console-tested build by name and SHA-256. The build uses the UTC timestamp of the tested release so the package can be reproduced. The Windows and Linux builds matched the console-tested file byte for byte.

| Output | Expected value |
| --- | --- |
| Size | 505,413,632 bytes |
| Package SHA-256 | `17651b7e8ef29d28eca5efe6b237e6cf5e9e383162605596e6b8c7e90cf8b73d` |
| SHA-256 of the 256-byte header signature | `9151100b9f846594c843ad663a00c75b864e2a6d3310e7a34e182281bfc16d3a` |

On Windows, run `Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\Cuphead\1.04.1.pkg'` with your output path. On Linux, use `sha256sum "$output"`. If your package differs, compare the hashes of the modified files below.

| File in Media | SHA-256 |
| --- | --- |
| Modules/Il2CppUserAssemblies.prx | `d046bb9ff911cfbfa3d2d03913cfe1191696b73d68307dc56eb57b2784d99f8b` |
| level0 | `5cdc68159468143a508c006b3b62a665d059d42a1833da562986ed8aceccfb8f` |
| resources.assets | `c7898c7867503862d3df7bef040a7f597c0d62dab75954ee6dc5d328e1bf742b` |
| sharedassets3.assets | `807ef8cdfee9eb29bbe103ff07887154e67e2762532c45d4f5ee39e826fa832a` |
| sharedassets8.assets | `bc2a40da683d87b4e6f35dcc96058383b470d16516678182004f46c9d337e746` |
| sharedassets9.assets | `eef0070ac57d35e595217b531138f9a872c247e674aa2c985738fa4851f2a62f` |

If an input check fails, check the edition, file sizes and hashes above. If the module check fails, verify your LLVM version. For a library error, check the exact revision and PowerShell version. Keep all checks enabled.

## Play and roll back

Tested with the PS4 edition on PS5 Pro using PS4Mount. Physical PS4 hardware and native PS5 games were outside the test setup.

1. Close Cuphead. Keep your saves, game, official update and DLC backed up. Enable the DLC.
2. Put the generated `1.04.1.pkg` alongside the originals on USB in `PS4/Cuphead - CUSA20469/`. If another mod is there, move that mod out of the scan area first. Keep one active mod.
3. Rescan in PS4Mount. Verify the active filename is **1.04.1.pkg** and that the DLC appears. The game version remains **01.04**.
4. Follow [Controls](#controls). Check separate movement, firing and meters. Pause, retry and return to the map.
5. To roll back, close Cuphead, move the mod out of the scanned folders, rescan and confirm that the original 01.04 update is active.

### Optional developer checks

To exercise the controller and positioning logic locally, install Unicorn in a separate Python environment. Run these commands from the source directory with a fresh `build` directory. They use mocked game calls and need no package files.

```powershell
python -m pip install unicorn==2.1.4
New-Item -ItemType Directory -Path build
clang -target x86_64-unknown-freebsd -c coop.s -o build/coop.o
ld.lld -T coop.ld --entry=choose_count -o build/coop.elf build/coop.o
python -B check_roster.py build/coop.elf
```

## Español

**Cooperativo local para cuatro mandos en la edición europea de PS4.** Si ya descargaste la primera 1.04.1, vuelve a descargar las fuentes en otra carpeta. Se reemplazaron la etiqueta y el historial. El módulo actualizado empieza por `d046bb9f`. El anterior empezaba por `9023d7a7`.

1. Comprueba los [tres hashes de entrada](#required-backups) de tus copias de CUSA20469. Necesitas la base 01.00, el update completo 01.04 y el DLC. Puedes omitir la 01.01.
2. Elige [Windows](#build-on-windows) o [Linux](#build-on-linux). En Linux x86-64 abre Bash en la carpeta que contiene `build.ps1` y ejecuta los tres bloques en orden, en la misma terminal. El primero prepara PowerShell, LLVM y Pillow sin permisos de administrador. El segundo fija la revisión de LibOrbisPkg. Ajusta `base`, `update`, `dlc` y `output` antes de compilar. Verifica los 35 controles, los 227 archivos y el [SHA-256 del paquete](#verify-your-result). Los archivos generados en Windows y Linux coincidieron byte por byte, incluida la firma de cabecera. El paquete contiene datos del juego y debe permanecer privado.
3. Con el juego cerrado, guarda una copia de tus partidas y conserva los originales. Coloca el mod en `PS4/Cuphead - CUSA20469/1.04.1.pkg` en el USB. Vuelve a explorar con PS4Mount. Comprueba el archivo activo y el DLC. Seguirás viendo 01.04 como versión del juego. Para volver atrás, retira solo el mod y vuelve a explorar.
4. Conecta los mandos con usuarios distintos. P1 elige entre Cuphead y Mugman. P2 se incorpora como siempre. P3 y P4 entran directamente con X, incluso sin P2. En misiones normales son Ms. Chalice y Ms. Chalice dorada. Sus vidas y cartas aparecen arriba. En vuelo se distinguen por los aviones amarillo y verde.
5. Pulsa OPTIONS para pausar. Durante una misión, desde P1 pulsa izquierda para seleccionar a P3 o derecha para P4. Cuando aparezca el aviso bajo el retrato, X confirma la retirada y círculo la cancela. Si vuelven en el mismo intento, reciben 1 HP.
6. En pausa terrestre, mantén R1 o fijar con P3 o P4. Izquierda cambia el arma principal, derecha la secundaria, arriba el súper y abajo restablece la selección. Para revivir a un compañero con Chalice, atraviesa el corazón rosa con un dash.

La [galería](#gallery) y las [pruebas en consola](#verified-play) cubren el mapa, misiones, encuentros con plataformas móviles, aviones e interiores. En algunos casos se comprobó solo la posición inicial. En el mausoleo se pierde cuando un fantasma llega a la urna, aunque queden jugadores con vida.

## Roadmap

### Known limitations

- [ ] Check vertical and diagonal movement of both Chalice players on the map. The available walk cycle faces sideways. Verify actual movement separately from the animation.
- [ ] Keep every player visible at extreme map positions. The camera currently centers on the group.
- [ ] Add independent shop purchases, coin displays and saved inventories for P3 and P4. Confirm balances after finishing a level.
- [ ] Add separate controller configuration for P3 and P4. The controls menu still lists two players.
- [ ] Add dedicated removal rows for P3 and P4. Keep host confirmation.
- [ ] Add the blinking join prompt and the player welcome message for extra controllers.
- [ ] Test late controller connections, more bosses, DLC encounters and stage transitions with only one survivor. Monitor flight entry for another crash.
- [ ] Consider distinct costumes for the house, tutorial, mausoleum and other restricted rooms. Those rooms currently repeat the partner character. The pause portraits retain each player's identity.
- [ ] Evaluate EU 01.05 separately. This release requires 01.04.

En el mapa quedan pendientes las direcciones verticales y diagonales de Chalice y el encuadre cuando el grupo se separa mucho. La tienda, las monedas visibles y la configuración de controles siguen limitadas a dos puestos. También quedan los avisos de incorporación y las filas de retirada. Los trajes propios en interiores son una mejora opcional.

## Credits

- Cuphead and The Delicious Last Course belong to Studio MDHR. This fan project is independent of Studio MDHR and PlayStation.
- [PC mod reference](https://gamebanana.com/mods/706075) and [Victor Frangov's Switch prototype](https://github.com/victorfrangov/3playercuphead-on-switch) informed the investigation. The following MIT notice covers the referenced work.
- [LibOrbisPkg](https://github.com/thamrx/LibOrbisPkg/tree/223b1a2a6640bd7385c6ee264e401b94972da7b8) is a separate build dependency. Its own license applies.

<details>
<summary>MIT notice for the referenced Switch project</summary>

```text
MIT License

Copyright (c) 2026 Victor Frangov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
