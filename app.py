from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
import openpyxl
import os
import json
import datetime
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'vigenere_secret_key_2024'

UPLOAD_FOLDER = 'uploads'
RESULT_FOLDER = 'results'
HISTORY_FILE = 'history.json'
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

USERS = {
    'admin': generate_password_hash('admin123'),
    'user': generate_password_hash('user123')
}

CHAR_TABLE = [
    '1','2','3','4','5','6','7','8','9','0',
    'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
    'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z',
    '~','!','@','#','$','%','^','&','*','(',')','_','+','=','{','}','|','[',']','\\',':','"',';',"'",'<','>','?',',','.','/','_',' '
]
CHAR_TABLE = list(dict.fromkeys(CHAR_TABLE))
while len(CHAR_TABLE) < 94:
    CHAR_TABLE.append(chr(33 + len(CHAR_TABLE)))
CHAR_TABLE = CHAR_TABLE[:94]
CHAR_TO_INDEX = {c: i for i, c in enumerate(CHAR_TABLE)}
MOD = 94
FINGERPRINT_WORD = "VIGCRYPT_OK"

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def encrypt_char(p, k):
    pi = CHAR_TO_INDEX.get(p, -1)
    ki = CHAR_TO_INDEX.get(k, -1)
    if pi == -1 or ki == -1:
        return p
    return CHAR_TABLE[(pi + ki) % MOD]

def decrypt_char(c, k):
    ci = CHAR_TO_INDEX.get(c, -1)
    ki = CHAR_TO_INDEX.get(k, -1)
    if ci == -1 or ki == -1:
        return c
    return CHAR_TABLE[(ci - ki) % MOD]

def process_text(text, key, mode='encrypt'):
    if not key:
        return text
    result = []
    key_len = len(key)
    for i, char in enumerate(str(text)):
        k = key[i % key_len]
        result.append(encrypt_char(char, k) if mode == 'encrypt' else decrypt_char(char, k))
    return ''.join(result)

def make_fingerprint(key):
    return process_text(FINGERPRINT_WORD, key, 'encrypt')

def verify_key(encrypted_fingerprint, key):
    return process_text(encrypted_fingerprint, key, 'decrypt') == FINGERPRINT_WORD

def process_excel(filepath, key, mode='encrypt', output_path=None):
    wb = openpyxl.load_workbook(filepath)
    if mode == 'encrypt':
        new_wb = openpyxl.Workbook()
        new_ws = new_wb.active
        new_ws.title = "Sheet1"
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            for row in ws.iter_rows():
                row_data = []
                for cell in row:
                    val = cell.value
                    row_data.append(process_text(str(val), key, 'encrypt') if val is not None else None)
                new_ws.append(row_data)
        fp_ws = new_wb.create_sheet(title="_fp")
        fp_ws['A1'] = make_fingerprint(key)
        fp_ws.sheet_state = 'veryHidden'
        new_wb.save(output_path)
    else:
        if '_fp' in wb.sheetnames:
            stored_fp = wb['_fp']['A1'].value
            if stored_fp and not verify_key(stored_fp, key):
                raise ValueError("KUNCI_SALAH")
        new_wb = openpyxl.Workbook()
        new_ws = new_wb.active
        new_ws.title = "Hasil Dekripsi"
        for sheet_name in wb.sheetnames:
            if sheet_name == '_fp':
                continue
            ws = wb[sheet_name]
            for row in ws.iter_rows():
                row_data = []
                for cell in row:
                    val = cell.value
                    row_data.append(process_text(str(val), key, 'decrypt') if val is not None else None)
                new_ws.append(row_data)
        new_wb.save(output_path)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(entry):
    history = load_history()
    history.insert(0, entry)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history[:100], f)

def delete_history_item(index):
    history = load_history()
    if 0 <= index < len(history):
        removed = history.pop(index)
        fp = os.path.join(RESULT_FOLDER, removed.get('output', ''))
        if os.path.exists(fp):
            os.remove(fp)
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f)
        return True
    return False

def clear_all_history():
    history = load_history()
    for item in history:
        fp = os.path.join(RESULT_FOLDER, item.get('output', ''))
        if os.path.exists(fp):
            os.remove(fp)
    with open(HISTORY_FILE, 'w') as f:
        json.dump([], f)

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        if username in USERS and check_password_hash(USERS[username], password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            error = 'Username atau password salah!'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    history = load_history()
    total_enkripsi = sum(1 for h in history if h['mode'] == 'enkripsi')
    total_dekripsi = sum(1 for h in history if h['mode'] == 'dekripsi')
    return render_template('dashboard.html',
                           username=session['username'],
                           history=history[:5],
                           total_enkripsi=total_enkripsi,
                           total_dekripsi=total_dekripsi,
                           total=len(history))

@app.route('/enkripsi', methods=['GET', 'POST'])
def enkripsi():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'File tidak ditemukan'})
        file = request.files['file']
        key = request.form.get('key', '')
        if file.filename == '':
            return jsonify({'success': False, 'message': 'Tidak ada file yang dipilih'})
        if not key:
            return jsonify({'success': False, 'message': 'Kunci tidak boleh kosong'})
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            input_path = os.path.join(UPLOAD_FOLDER, f'{ts}_{filename}')
            output_filename = f'enkripsi_{ts}_{filename}'
            output_path = os.path.join(RESULT_FOLDER, output_filename)
            file.save(input_path)
            try:
                process_excel(input_path, key, mode='encrypt', output_path=output_path)
                save_history({'mode': 'enkripsi', 'filename': filename, 'output': output_filename,
                              'user': session['username'], 'waktu': datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S'), 'timestamp': ts})
                return jsonify({'success': True, 'message': 'Enkripsi berhasil!', 'download': url_for('download', filename=output_filename)})
            except Exception as e:
                return jsonify({'success': False, 'message': f'Error: {str(e)}'})
        return jsonify({'success': False, 'message': 'Format file tidak didukung. Gunakan .xlsx'})
    return render_template('enkripsi.html', username=session['username'])

@app.route('/dekripsi', methods=['GET', 'POST'])
def dekripsi():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'File tidak ditemukan'})
        file = request.files['file']
        key = request.form.get('key', '')
        if file.filename == '':
            return jsonify({'success': False, 'message': 'Tidak ada file yang dipilih'})
        if not key:
            return jsonify({'success': False, 'message': 'Kunci tidak boleh kosong'})
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            input_path = os.path.join(UPLOAD_FOLDER, f'{ts}_{filename}')
            output_filename = f'dekripsi_{ts}_{filename}'
            output_path = os.path.join(RESULT_FOLDER, output_filename)
            file.save(input_path)
            try:
                process_excel(input_path, key, mode='decrypt', output_path=output_path)
                save_history({'mode': 'dekripsi', 'filename': filename, 'output': output_filename,
                              'user': session['username'], 'waktu': datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S'), 'timestamp': ts})
                return jsonify({'success': True, 'message': 'Dekripsi berhasil! File siap diunduh.', 'download': url_for('download', filename=output_filename)})
            except ValueError as e:
                if 'KUNCI_SALAH' in str(e):
                    if os.path.exists(output_path):
                        os.remove(output_path)
                    return jsonify({'success': False, 'wrong_key': True, 'message': 'Kunci yang Anda masukkan salah! Periksa kembali kunci enkripsi yang digunakan.'})
                return jsonify({'success': False, 'message': f'Error: {str(e)}'})
            except Exception as e:
                if os.path.exists(output_path):
                    os.remove(output_path)
                return jsonify({'success': False, 'message': f'Error: {str(e)}'})
        return jsonify({'success': False, 'message': 'Format file tidak didukung. Gunakan .xlsx'})
    return render_template('dekripsi.html', username=session['username'])

@app.route('/riwayat')
def riwayat():
    if 'username' not in session:
        return redirect(url_for('login'))
    history = load_history()
    return render_template('riwayat.html', username=session['username'], history=history)

@app.route('/riwayat/hapus/<int:index>', methods=['POST'])
def hapus_riwayat(index):
    if 'username' not in session:
        return jsonify({'success': False}), 401
    return jsonify({'success': delete_history_item(index)})

@app.route('/riwayat/hapus-semua', methods=['POST'])
def hapus_semua_riwayat():
    if 'username' not in session:
        return jsonify({'success': False}), 401
    clear_all_history()
    return jsonify({'success': True})

@app.route('/download/<filename>')
def download(filename):
    if 'username' not in session:
        return redirect(url_for('login'))
    path = os.path.join(RESULT_FOLDER, filename)
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "File tidak ditemukan", 404

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(RESULT_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
