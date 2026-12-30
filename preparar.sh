#!/bin/bash
# Blender, gerador MPFB (GitHub) e pacotes livres (CC0) do MakeHuman
set -e
mkdir -p ~/bl ~/pac
if [ ! -x ~/bl/blender ]; then sleep $((RANDOM % 12)); for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done; fi
for p in "makehuman_system_assets makehuman_system_assets_cc0" "skins01 skins01_cc0" "skins02 skins02_cc0" "hair01 hair01_cc0" "hair02 hair02_cc0" "eyebrows01 eyebrows01_cc0" "eyelashes01 eyelashes01_cc0" "shoes01 shoes01_cc0" "gloves01 gloves01_cc0" "masks01 masks01_cc0" "hats01 hats01_cc0" "suits01 suits01_cc0" "pants01 pants01_cc0" "shirts01 shirts01_cc0" "equipment01 equipment01_cc0"; do set -- $p
  [ -s ~/pac/$2.zip ] || for h in files files2; do curl -fsSL --max-time 400 -o ~/pac/$2.zip "https://$h.makehumancommunity.org/asset_packs/$1/$2.zip" && break || rm -f ~/pac/$2.zip; done; done
ls -la ~/pac
rm -rf /tmp/mpfb2 && git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 /tmp/mpfb2
cd /tmp/mpfb2/src/mpfb && rm -f /tmp/mpfb.zip && zip -qr /tmp/mpfb.zip . && ~/bl/blender --command extension install-file -r user_default -e /tmp/mpfb.zip
cat > /tmp/pac.py <<'P'
import glob,os
from bl_ext.user_default.mpfb.services import AssetService, LocationService
d=LocationService.get_user_data(); print("DADOS",d)
for z in glob.glob(os.path.expanduser("~/pac/*.zip")): print("PACOTE",os.path.basename(z),AssetService.install_asset_pack_zip(z,d,"FIX")[:2])
P
~/bl/blender -b -P /tmp/pac.py 2>&1 | grep -E "DADOS|PACOTE|Error|Trace" 
