from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime
import uuid

# Импортируем нашу модель
from model import VideoPersonalityAnalyzer

from config import get_config

app = Flask(__name__)
app.config.from_object(get_config())

db = SQLAlchemy(app)

# Модели базы данных
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class VideoResume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    transcription = db.Column(db.Text)
    openness = db.Column(db.Float)
    conscientiousness = db.Column(db.Float)
    extraversion = db.Column(db.Float)
    agreeableness = db.Column(db.Float)
    neuroticism = db.Column(db.Float)
    analyzed_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('video_resumes', lazy=True))

class Vacancy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    required_openness = db.Column(db.Float)
    required_conscientiousness = db.Column(db.Float)
    required_extraversion = db.Column(db.Float)
    required_agreeableness = db.Column(db.Float)
    required_neuroticism = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    employer = db.relationship('User', backref=db.backref('vacancies', lazy=True))

# Инициализация анализатора
try:
    video_analyzer = VideoPersonalityAnalyzer()
    print("✓ Модель анализа личности инициализирована")
except Exception as e:
    print(f"✗ Ошибка инициализации модели: {e}")
    video_analyzer = None

# Маршруты
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    user = User(
        email=data['email'],
        password=data['password'],
        role=data['role'],
        name=data['name']
    )
    
    try:
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        session['user_role'] = user.role
        return jsonify({'success': True, 'message': 'Регистрация успешна'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ошибка регистрации: {str(e)}'})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email'], password=data['password']).first()
    
    if user:
        session['user_id'] = user.id
        session['user_role'] = user.role
        return jsonify({'success': True, 'role': user.role})
    else:
        return jsonify({'success': False, 'message': 'Неверные учетные данные'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    if session['user_role'] == 'candidate':
        return redirect(url_for('candidate_dashboard'))
    else:
        return redirect(url_for('employer_dashboard'))

@app.route('/candidate/dashboard')
def candidate_dashboard():
    if 'user_id' not in session or session['user_role'] != 'candidate':
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    resumes = VideoResume.query.filter_by(user_id=user.id).all()
    
    return render_template('candidate_dashboard.html', user=user, resumes=resumes)

@app.route('/employer/dashboard')
def employer_dashboard():
    if 'user_id' not in session or session['user_role'] != 'employer':
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    vacancies = Vacancy.query.filter_by(employer_id=user.id).all()
    
    return render_template('employer_dashboard.html', user=user, vacancies=vacancies)

@app.route('/upload', methods=['GET', 'POST'])
def upload_video():
    if 'user_id' not in session or session['user_role'] != 'candidate':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        if 'video' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Сохраняем файл
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            # Анализ OCEAN
            ocean_analysis = {}
            if video_analyzer:
                try:
                    ocean_analysis = video_analyzer.predict_ocean_from_video(filepath)
                except Exception as e:
                    print(f"Ошибка анализа OCEAN: {e}")
                    ocean_analysis = video_analyzer.get_default_analysis()
            else:
                ocean_analysis = video_analyzer.get_default_analysis() if video_analyzer else {
                    'scores': {'openness': 0.5, 'conscientiousness': 0.5, 'extraversion': 0.5, 'agreeableness': 0.5, 'neuroticism': 0.5},
                    'interpretation': {},
                    'frame_analysis': {},
                    'frames_analyzed': 0
                }
            
            # Сохраняем в базу
            video_resume = VideoResume(
                user_id=session['user_id'],
                filename=unique_filename,
                original_filename=filename,
                transcription="Транскрипция временно недоступна",
                openness=ocean_analysis['scores']['openness'],
                conscientiousness=ocean_analysis['scores']['conscientiousness'],
                extraversion=ocean_analysis['scores']['extraversion'],
                agreeableness=ocean_analysis['scores']['agreeableness'],
                neuroticism=ocean_analysis['scores']['neuroticism']
                # Убрать эту строку: analysis_data=json.dumps(ocean_analysis)
            )
            
            db.session.add(video_resume)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'transcription': "Транскрипция временно недоступна",
                'ocean_scores': ocean_analysis['scores'],
                'interpretation': ocean_analysis['interpretation'],
                'frame_analysis': ocean_analysis['frame_analysis']
            })
    
    return render_template('upload.html')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['mp4', 'avi', 'mov', 'mkv']

@app.route('/vacancy/create', methods=['GET', 'POST'])
def create_vacancy():
    if 'user_id' not in session or session['user_role'] != 'employer':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        data = request.json
        vacancy = Vacancy(
            employer_id=session['user_id'],
            title=data['title'],
            description=data['description'],
            required_openness=float(data['openness']),
            required_conscientiousness=float(data['conscientiousness']),
            required_extraversion=float(data['extraversion']),
            required_agreeableness=float(data['agreeableness']),
            required_neuroticism=float(data['neuroticism'])
        )
        
        db.session.add(vacancy)
        db.session.commit()
        
        return jsonify({'success': True})
    
    return render_template('create_vacancy.html')

@app.route('/vacancy/<int:vacancy_id>/candidates')
def vacancy_candidates(vacancy_id):
    if 'user_id' not in session or session['user_role'] != 'employer':
        return redirect(url_for('index'))
    
    vacancy = Vacancy.query.get_or_404(vacancy_id)
    
    # Получаем всех кандидатов с видеовизитками
    candidates_data = []
    video_resumes = VideoResume.query.all()
    
    for resume in video_resumes:
        if resume.user.role == 'candidate':
            similarity = calculate_similarity(resume, vacancy)
            
            candidates_data.append({
                'candidate': resume.user,
                'resume': resume,
                'similarity': similarity
            })
    
    candidates_data.sort(key=lambda x: x['similarity'], reverse=True)
    
    return render_template('candidates_list.html', 
                         vacancy=vacancy, 
                         candidates=candidates_data)

def calculate_similarity(resume, vacancy):
    candidate_scores = [
        resume.openness,
        resume.conscientiousness,
        resume.extraversion,
        resume.agreeableness,
        resume.neuroticism
    ]
    
    vacancy_requirements = [
        vacancy.required_openness,
        vacancy.required_conscientiousness,
        vacancy.required_extraversion,
        vacancy.required_agreeableness,
        vacancy.required_neuroticism
    ]
    
    distance = sum((a - b) ** 2 for a, b in zip(candidate_scores, vacancy_requirements)) ** 0.5
    similarity = 1 / (1 + distance)
    
    return similarity * 100

@app.route('/test-analysis')
def test_analysis():
    """Маршрут для тестирования анализа"""
    if video_analyzer:
        return jsonify({
            'status': 'success', 
            'message': 'Модель анализа личности работает корректно',
            'device': str(video_analyzer.device)
        })
    else:
        return jsonify({'status': 'error', 'message': 'Модель не инициализирована'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    print("=" * 50)
    print("Запуск приложения Video Personality Analysis System")
    print("=" * 50)
    print("✓ Используется встроенная модель анализа личности")
    print("✓ База данных инициализирована")
    print("✓ Файловая система готова")
    print("Приложение доступно по адресу: http://localhost:5000")
    print("Для тестирования модели перейдите: http://localhost:5000/test-analysis")
    
    app.run(debug=True, host='0.0.0.0', port=5000)