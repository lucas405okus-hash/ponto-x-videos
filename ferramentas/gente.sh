#!/bin/bash
# Pacote CC0 do MakeHuman (pele, roupa, cabelo) + Blender com MPFB
bash "$(dirname $0)/blender.sh" mpfb > /tmp/prep.txt 2>&1 || tail -5 /tmp/prep.txt
mkdir -p ~/mh; cd ~/mh
if [ ! -d data ]; then
  for u in https://files2.makehumancommunity.org https://files.makehumancommunity.org http://files2.makehumancommunity.org; do
    curl -fsSL --retry 3 -o /tmp/a.zip $u/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip && mkdir -p data && unzip -qo /tmp/a.zip -d data && echo "PACOTE $u" && break; done
fi
find data -type f | sed 's/[^/]*$//' | sort | uniq -c
find data -name "*.mhclo" -o -name "*.mhmat" | head -150
curl -fsSL https://static.makehumancommunity.org/assets/assetpacks.html | grep -oE 'href="[^"]*(zip|assetpacks/[^"]*)"' | head -60
grep -nA22 "def add_mhclo_asset\|def set_character_skin\|def _add_mhclo" /tmp/mpfb2/src/mpfb/services/humanservice.py | head -90
