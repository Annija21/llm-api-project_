import os
import json
import unicodedata
from config import INPUT_PATH, OUTPUT_PATH


def normalize_text(text):
    """Normalizē tekstu: uz mazajiem burtiem + noņem diakritiskās zīmes (ā -> a, š -> s)."""
    text = text.lower()
    return ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )


def read_file(filename):
    """Nolasa faila saturu ar UTF-8 kodējumu."""
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()


def fake_model_api(jd_text, cv_text):
    """Salīdzina JD un CV, nosaka stiprās puses, trūkstošās prasmes un kopējo atbilstību."""
    jd_norm = normalize_text(jd_text)
    cv_norm = normalize_text(cv_text)

    # Prasmes (vienkāršoti saknes)
    skills = {
        "python": "Python zināšanas",
        "sql": "SQL prakse",
        "masinmacis": "Mašīnmācīšanās zināšanas",
        "vadib": "Vadības pieredze",
        "web": "Web izstrādes pieredze",
        "html": "HTML zināšanas",
        "css": "CSS zināšanas",
    }

    # Tikai JD minētās prasmes
    jd_required = [k for k in skills.keys() if k in jd_norm]
    # CV satur šīs prasmes
    found = [k for k in jd_required if k in cv_norm]

    # Aprēķina procentu pēc prasību daudzuma
    if jd_required:
        score = int((len(found) / len(jd_required)) * 100)
    else:
        score = 0

    # Stiprās un trūkstošās puses
    strengths = [skills[k] for k in found] if found else ["Vispārīgas prasmes"]
    missing = [skills[k] for k in jd_required if k not in cv_norm]
    if not missing:
        missing = ["Nav būtisku trūkumu"]

    # Kopspriedums
    if score >= 70:
        verdict = "strong match"
    elif score >= 40:
        verdict = "possible match"
    else:
        verdict = "not a match"

    return {
        "match_score": score,
        "summary": f"Kandidāta CV atbilstības līmenis ir {score}%.",
        "strengths": strengths,
        "missing_requirements": missing,
        "verdict": verdict
    }


def generate_report(data, filename):
    """Izveido Markdown atskaiti ar rezultātiem."""
    report = f"""
# CV Novērtējums

**Atbilstības procents:** {data['match_score']}%  
**Kopsavilkums:** {data['summary']}  

### Stiprās puses:
- {"; ".join(data['strengths'])}

### Trūkst:
- {"; ".join(data['missing_requirements'])}

**Kopspriedums:** {data['verdict']}
"""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)


def main():
    """Galvenā programma — nolasa JD, salīdzina CV failus, izveido JSON un Markdown atskaites."""
    jd = read_file(os.path.join(INPUT_PATH, "jd.txt"))
    cvs = ["cv1.txt", "cv2.txt", "cv3.txt"]

    for cv in cvs:
        cv_text = read_file(os.path.join(INPUT_PATH, cv))
        result = fake_model_api(jd, cv_text)

        # Izvada terminālī pārskatāmu info
        print(f"\n--- {cv} ---")
        print(f"Score: {result['match_score']}%")
        print("Strengths:", result["strengths"])
        print("Missing:", result["missing_requirements"])
        print("Verdict:", result["verdict"])

        # Saglabā JSON
        json_file = os.path.join(OUTPUT_PATH, cv.replace(".txt", ".json"))
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        # Saglabā Markdown atskaiti
        report_file = os.path.join(OUTPUT_PATH, cv.replace(".txt", "_report.md"))
        generate_report(result, report_file)


if __name__ == "__main__":
    main()

