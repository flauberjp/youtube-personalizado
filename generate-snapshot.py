#!/usr/bin/env python3
"""Regenera feed-snapshot.json com os RSS diretos dos 21 canais.

O curl não sofre CORS (só o navegador sofre), então o RSS direto funciona
aqui e o arquivo gerado vira o feed inicial do app quando não há cache nem
sync ao vivo disponível.

Uso (a partir da pasta do app):
    python3 generate-snapshot.py

Saída: feed-snapshot.json — {generatedAt, generatedAtDate, channels,
videos, source, items: [{videoId, title, channelName, channelId,
published, timestamp, thumbnail}]}, ordenado por data (mais recente
primeiro), no máximo 600 vídeos. Os IDs dos canais estão no DEFAULT_CHANNELS
de index.html — se mudar um canal lá, mude aqui também.
"""
import subprocess
import xml.etree.ElementTree as ET
import json
import datetime
import pathlib
import re
import sys

CHANNELS = [
    ("TED", "@TED", "UCAuUUnT6oDeKwE6v1NGQxug"),
    ("Java", "@java", "UCmRtPmgnQ04CMUpSUqPfhxQ"),
    ("BMFVR", "@bmfvr", "UCBJ1rwS7ARoCWLdab0wLD-Q"),
    ("Cas and Chary XR", "@casandchary", "UCN0FGqUt7e79xKoPAZQ8tww"),
    ("Fatos Desconhecidos", "@fatosdesconhecidos", "UCbAiIkPobUFy71zlmwVw3jw"),
    ("Roberto Coviello", "", "UCat2tlm29PRViBe8_yz4j5Q"),
    ("ThrillSeeker", "", "UCSbdMXOI_3HGiFviLZO6kNA"),
    ("Google DeepMind", "@GoogleDeepMind", "UCP7jMXSY2xbc3KCAE0MHQ-A"),
    ("Lurucas VR", "@lurucasvr", "UCCWx9yfQC4wMDuPmszpWa-A"),
    ("Dinheiro Descomplicado", "", "UCnD7qMT-ymczMl7DIAncZZw"),
    ("Meta Developers", "@MetaDevelopers", "UCP_lo1MFyx5IXDeD9s_6nUw"),
    ("The Tech Chap", "@thetechchap", "UCzlXf-yUIaOpOjEjPrOO9TA"),
    ("Qualquer Estrada", "@QualquerEstrada", "UCw4S1KBdhY1YBCCK9Wa57hw"),
    ("Fireship", "@Fireship", "UCsBjURrPoezykLs9EqgamOA"),
    ("Nova Acrópole Brasil", "@NovaAcropole", "UCAMO_xP86YB4FSHD1Mi_GpA"),
    ("InfoWorld", "@InfoWorld", "UC46BCt0WGx7_BHvkSlQnEFw"),
    ("Boston Dynamics", "@BostonDynamics", "UC7vVhkEfw4nOGp8TyDk7RcQ"),
    ("Porta dos Fundos", "@portadosfundos", "UCEWHPFNilsT0IfQfutVzsag"),
    ("Kim Kataguiri", "@kimkataguiri", "UCpHQyEuBXwYBvXC1_NResCg"),
    ("Hugh Hou", "@hughhou", "UCeEqIv7lVwOOLnwxuuhQFuQ"),
    ("Google Cloud", "@GoogleCloud", "UCTMRxtyHoE3LPcrl-kT4AQQ"),
]

NS = {"a": "http://www.w3.org/2005/Atom",
      "yt": "http://www.youtube.com/xml/schemas/2015"}


def main() -> int:
    videos = []
    failed = []
    for name, _handle, cid in CHANNELS:
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
        out = f"/tmp/snap_{cid}.xml"
        subprocess.run(["curl", "-s", "--max-time", "15",
                        "-A", "Mozilla/5.0", "-o", out, url],
                       capture_output=True)
        try:
            root = ET.parse(out).getroot()
        except Exception as exc:  # noqa: BLE001 - relata e segue
            print(f"{name}: FALHOU ({exc})")
            failed.append(name)
            continue
        entries = root.findall("a:entry", NS)
        print(f"{name}: {len(entries)} vídeos")
        for entry in entries:
            vid = entry.find("yt:videoId", NS).text.strip()
            title = entry.find("a:title", NS).text.strip()
            pub = entry.find("a:published", NS).text.strip()
            author = entry.find("a:author/a:name", NS)
            author = author.text.strip() if author is not None else name
            ts = int(datetime.datetime.fromisoformat(
                pub.replace("Z", "+00:00")).timestamp() * 1000)
            videos.append({
                "videoId": vid, "title": title, "channelName": author,
                "channelId": cid, "published": pub, "timestamp": ts,
                "thumbnail": f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
            })
    videos.sort(key=lambda v: -v["timestamp"])
    videos = videos[:600]
    assert len({v["videoId"] for v in videos}) == len(videos)
    assert all(re.fullmatch(r"[A-Za-z0-9_-]{11}", v["videoId"])
               for v in videos)
    now = datetime.datetime.now(datetime.timezone.utc)
    snap = {
        "generatedAt": now.isoformat(),
        "generatedAtDate": now.date().isoformat(),
        "channels": len(CHANNELS),
        "videos": len(videos),
        "source": "YouTube RSS direto (youtube.com/feeds/videos.xml), "
                  "gerado com curl — sem CORS no servidor",
        "items": videos,
    }
    path = pathlib.Path(__file__).with_name("feed-snapshot.json")
    path.write_text(json.dumps(snap, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print(f"TOTAL: {len(videos)} vídeos em {path} "
          f"({path.stat().st_size} bytes)")
    if failed:
        print("Canais que falharam:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
