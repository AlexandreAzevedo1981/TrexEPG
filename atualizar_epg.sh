#!/bin/sh
# Atualiza o EPG com um EPG de origem novo. A playlist M3U nunca e alterada.
# Uso:  ./atualizar_epg.sh epg_origem.xml.gz playlist1.m3u
set -e
cd "$(dirname "$0")"
python3 00_preparar.py --epg "$1" --m3u "$2"
python3 construir_epg.py --epg "$1" --saida EPG_tmp.xml.gz
python3 compactar.py EPG_tmp.xml.gz EPG_playlist1.xml.gz
rm -f EPG_tmp.xml.gz
echo "Pronto: EPG_playlist1.xml.gz"
