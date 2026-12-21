"""Portable offline analysis package; independent of Home Assistant."""
import base64
import csv
import html
import io
import json
import zipfile
from datetime import datetime

def dump(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False)

def csv_text(headers,rows):
    out=io.StringIO(newline="")
    writer=csv.writer(out)
    writer.writerow(headers)
    for row in rows:
        writer.writerow([("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v) for v in row])
    return out.getvalue()

def report(data):
    esc=lambda v:html.escape(str(v))
    config=data["configuration_at_export"]
    parts=["<!doctype html><html lang='de'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Heizungsanalyse</title><style>body{font:16px system-ui;max-width:1000px;margin:auto;padding:20px;color:#243344}section{border:1px solid #ccd5de;border-radius:12px;padding:16px;margin:12px 0}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:8px;border-bottom:1px solid #ddd}svg{width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}small{color:#576575}</style><h1>Heizungsanalyse</h1>",
           "<p>"+esc(data["period"]["start"])+" bis "+esc(data["period"]["end"])+"</p>",
           "<p>Historische Zustände: "+esc(data.get("coverage",{}).get("state_records",0))+". Zeitstempel in UTC; Zeitzone: "+esc(data["timezone"])+".</p>"]
    for room in config["rooms"]:
        rid=room["id"]
        decision=data["current_decisions"]["rooms"].get(rid,{})
        sources=[(key,v) for key,v in data["sources"].items() if (v.get("current") or {}).get("attributes",{}).get("heating_manager_room")==rid and key.startswith("climate.")]
        parts.append("<section><h2>"+esc(room["name"])+"</h2><p>Aktuell: "+esc(decision.get("actual_temperature","–"))+" °C · Soll: "+esc(decision.get("temperature","–"))+" °C · "+esc(decision.get("reason","–"))+"</p>")
        metrics=data.get("summary",{}).get(rid,{})
        if metrics:
            parts.append("<p>Mittlere absolute Sollwertabweichung: "+esc(metrics["mean_absolute_error_c"])+" °C · Innerhalb ±0,5 °C: "+esc(metrics["within_half_degree_percent"])+" % · Auswertbare Stunden: "+esc(metrics["valid_hours"])+"</p>")
        for key,source in sources:
            rows=source["history"]
            points=[]
            for row in rows:
                a=row["attributes"]
                try:
                    t=datetime.fromisoformat(row["time"]).timestamp()
                    points.append((t,a.get("current_temperature"),a.get("temperature")))
                except (ValueError,TypeError):
                    continue
            if points:
                lo=datetime.fromisoformat(data["period"]["start"]).timestamp()
                hi=datetime.fromisoformat(data["period"]["end"]).timestamp()
                vals=[v for p in points for v in p[1:] if isinstance(v,(int,float))]
                if vals:
                    bottom=min(vals)-1;top=max(vals)+1
                    parts.append("<svg viewBox='0 0 640 220' role='img' aria-label='Ist- und Solltemperatur'><path d='M40 10 V190 H630' fill='none' stroke='#888'/>")
                    for idx,color in [(1,"#2475ac"),(2,"#d17b28")]:
                        seg=[];prev=None
                        for p in points:
                            if not isinstance(p[idx],(int,float)):
                                if seg:parts.append("<polyline fill='none' stroke='"+color+"' stroke-width='2' points='"+ " ".join(seg)+"'/>")
                                seg=[];prev=None;continue
                            x=40+590*max(0,min(1,(p[0]-lo)/max(1,hi-lo)));y=190-180*(p[idx]-bottom)/(top-bottom)
                            if prev is not None:seg.append(f"{x:.2f},{prev:.2f}")
                            seg.append(f"{x:.2f},{y:.2f}");prev=y
                        if seg:parts.append("<polyline fill='none' stroke='"+color+"' stroke-width='2' points='"+ " ".join(seg)+"'/>")
                    parts.append("<text x='2' y='15' font-size='10'>"+esc(round(top,1))+"</text><text x='2' y='190' font-size='10'>"+esc(round(bottom,1))+"</text></svg><small>Blau: Ist · Orange: Soll · gesamter Exportzeitraum. Zustände bis zur nächsten Meldung fortgeschrieben; Lücken können unentdeckt bleiben.</small>")
            else:parts.append("<p>Keine aufgezeichneten Raumthermostatdaten im Zeitraum.</p>")
        parts.append("<details><summary>Heizzeiten und Einstellungen</summary><pre>"+esc(json.dumps(room,ensure_ascii=False,indent=2))+"</pre></details></section>")
    parts.append("<section><h2>Datenqualität und Grenzen</h2><ul>"+"".join("<li>"+esc(v)+"</li>" for v in data["limitations"])+"</ul><details><summary>Fehlende Quellen</summary><pre>"+esc(json.dumps(data.get("coverage",{}),ensure_ascii=False,indent=2))+"</pre></details></section>")
    return "".join(parts)

def summarize(data):
    summary={}
    for room in data["configuration_at_export"]["rooms"]:
        rid=room["id"]
        for entity,source in data["sources"].items():
            if not entity.startswith("climate.") or (source.get("current") or {}).get("attributes",{}).get("heating_manager_room")!=rid:
                continue
            start=datetime.fromisoformat(data["period"]["start"]).timestamp()
            end=datetime.fromisoformat(data["period"]["end"]).timestamp()
            rows=source["history"]
            total=error=within=heating=0.0
            for i,row in enumerate(rows):
                a=row["attributes"]
                t=max(start,datetime.fromisoformat(row["time"]).timestamp())
                nxt=min(end,datetime.fromisoformat(rows[i+1]["time"]).timestamp()) if i+1<len(rows) else end
                duration=max(0,nxt-t)
                actual,target=a.get("current_temperature"),a.get("temperature")
                if row["state"] in ("unknown","unavailable") or not isinstance(actual,(int,float)) or not isinstance(target,(int,float)):
                    continue
                total+=duration
                error+=abs(actual-target)*duration
                within+=duration if abs(actual-target)<=0.5 else 0
                heating+=duration if a.get("hvac_action")=="heating" else 0
            summary[rid]={"valid_hours":round(total/3600,2),"mean_absolute_error_c":round(error/total,2) if total else None,"within_half_degree_percent":round(100*within/total,1) if total else None,"heating_hours_during_valid_intervals":round(heating/3600,2)}
    return summary

def make_package(data,profile="full"):
    data=dict(data)
    data["summary"]=summarize(data)
    data["limitations"]=list(data["limitations"])+["Statistics are duration-weighted using recorded states held until the next update; downtime can overestimate coverage. Window pauses are included."]
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("BITTE ZUERST LESEN.txt","Heizungsanalyse\n\nFür Menschen: Analysebericht.html im Browser öffnen.\nFür KI: Dateien im Ordner gemeinsam an die KI übergeben, beginnend mit Analyseanleitung.md.\nJe nach gewähltem Profil ist nur einer der Ordner enthalten.\nPrivate Daten vor Weitergabe prüfen. Keine automatische Übertragung.\n")
        if profile in ("full","human"):
            z.writestr("Für Menschen/Analysebericht.html",report(data))
            z.writestr("Für Menschen/Messwerte.csv",csv_text(["Zeit","Quelle","Zustand","Isttemperatur","Solltemperatur","Heizaktivität"],((r["time"],e,r["state"],r["attributes"].get("current_temperature"),r["attributes"].get("temperature"),r["attributes"].get("hvac_action")) for e,s in data["sources"].items() for r in s["history"])))
        if profile in ("full","ai"):
            z.writestr("Für KI/Analyseanleitung.md","# Heizungsanalyse\nAnalysiere Konfiguration, Messwerte, Ereignisse und Datenqualität gemeinsam. Unterscheide Beobachtung, Schlussfolgerung und Empfehlung. Berücksichtige Zeitplan, Fensterpause, Abwesenheit und externe Fühler. Keine Energieverbrauchsschätzung ohne Messung. CSV enthält Zustandsänderungen, keine gleichmäßig getakteten Stichproben. Leere Felder sind fehlende Werte; unknown/unavailable sind keine Messwerte. Zeitstempel ISO 8601. Anfangszustände können vor dem Zeitraum liegen.\n")
            meta={k:v for k,v in data.items() if k not in ("sources","configuration_at_export","journal")}
            meta["source_current"]={e:s["current"] for e,s in data["sources"].items()}
            z.writestr("Für KI/Konfiguration.json",dump(data["configuration_at_export"]))
            z.writestr("Für KI/Datenqualität und Kontext.json",dump(meta))
            z.writestr("Für KI/Messwerte und Zustände.csv",csv_text(["time","entity","state","attributes_json"],((r["time"],e,r["state"],dump(r["attributes"])) for e,s in data["sources"].items() for r in s["history"])))
            z.writestr("Für KI/Ereignisprotokoll.jsonl","\n".join(dump(x) for x in data.get("journal",[])))
    return base64.b64encode(out.getvalue()).decode("ascii")
