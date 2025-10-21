from flask import Flask, request, jsonify, send_file, abort
from pathlib import Path
import json

app = Flask(__name__)

DATA_PATH = Path("/app/data/expenses.json")
DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
if not DATA_PATH.exists():
    DATA_PATH.write_text("[]", encoding="utf-8")

def read_data():
    try:
        content = DATA_PATH.read_text(encoding="utf-8")
        if not content:
            return []
        return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def write_data(data):
    DATA_PATH.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")

@app.get("/api/records")
def get_records():
    data = read_data()
    return jsonify(data)

@app.post("/api/records")
def add_record():
    if not request.is_json:
        abort(400, description="Request must be JSON")
    
    new_record = request.get_json()
    if not new_record or 'title' not in new_record or 'amount' not in new_record:
        abort(400, description="Missing 'title' or 'amount'")
    
    try:
        amount = float(new_record['amount'])
    except (ValueError, TypeError):
        abort(400, description="'amount' must be a number")

    record_to_save = {
        'title': new_record['title'],
        'amount': amount,
        'date': new_record.get('date', '')
    }

    all_records = read_data()
    all_records.append(record_to_save)
    write_data(all_records)
    
    return jsonify(record_to_save), 201

@app.get("/api/summary")
def get_summary():
    records = read_data()
    return jsonify({
        'count': len(records),
        'total': sum(item.get('amount', 0) for item in records)
    })

@app.get("/api/download")
def download_json():
    if not DATA_PATH.exists() or DATA_PATH.stat().st_size == 0:
        return jsonify([])
    return send_file(DATA_PATH, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)