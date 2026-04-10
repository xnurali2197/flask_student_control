from flask import Flask, render_template, redirect, request, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime
from sqlalchemy.exc import IntegrityError
import re
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///student.db"
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)


DEFAULT_PROFILE_IMAGE = 'https://ui-avatars.com/api/?name={name}&size=400&background=667eea&color=fff&bold=true'



class Students(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    firstname = db.Column(db.String(50), nullable=False)
    lastname = db.Column(db.String(50), nullable=False)
    group = db.Column(db.String(50))
    birth = db.Column(db.DateTime(), nullable=False)
    image = db.Column(db.String(300))
    created_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Student {self.firstname} {self.lastname}>'

    def get_age(self):
        today = datetime.now()
        age = today.year - self.birth.year
        if today.month < self.birth.month or (today.month == self.birth.month and today.day < self.birth.day):
            age -= 1
        return age
    
    def get_image(self):
        """Returns student image or default avatar"""
        if self.image:
            return self.image
        return DEFAULT_PROFILE_IMAGE.format(name=f'{self.firstname}+{self.lastname}')


def validate_name(name):
    """Validate name format"""
    pattern = r"^[A-Za-zА-Яа-яЁё'\s]{2,30}$"
    
    if re.match(pattern, name):
        return True, f"'{name}' is valid."
    else:
        return False, f"'{name}' is invalid. Use only letters (2-30 characters)."


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    search_query = request.args.get('search', '')
    group_filter = request.args.get('group', '')
    
    query = Students.query
    
    if search_query:
        query = query.filter(
            (Students.firstname.ilike(f'%{search_query}%')) | 
            (Students.lastname.ilike(f'%{search_query}%'))
        )
    
    if group_filter:
        query = query.filter_by(group=group_filter)
    
    students = query.order_by(Students.created_date.desc()).all()
    groups = db.session.query(Students.group).distinct().all()
    groups = [g[0] for g in groups if g[0]]
    
    return render_template('index.html', students=students, groups=groups, 
                         search_query=search_query, selected_group=group_filter)


@app.route('/student/<int:id>')
def student_detail(id):
    student = Students.query.get_or_404(id)
    return render_template('student_detail.html', student=student)


@app.route('/student/add', methods=['GET', 'POST'])
def student_add():
    if request.method == 'POST':
        firstname = request.form['firstname'].capitalize().strip()
        lastname = request.form['lastname'].capitalize().strip()
        group = request.form['group'].capitalize().strip() or None
        birth = request.form['birth']


        f_valid, f_msg = validate_name(firstname)
        l_valid, l_msg = validate_name(lastname)

        if not f_valid:
            flash(f_msg, 'warning')
            return render_template('student_add.html')

        if not l_valid:
            flash(l_msg, 'warning')
            return render_template('student_add.html')


        try:
            birth_date = datetime.strptime(birth, "%Y-%m-%d")
        except ValueError:
            flash('Invalid date format!', 'error')
            return render_template('student_add.html')

        if birth_date > datetime.now() or birth_date < datetime(1900, 1, 1):
            flash('Birth date is out of valid range!', 'error')
            return render_template('student_add.html')


        exists_student = Students.query.filter_by(
            firstname=firstname,
            lastname=lastname,
            birth=birth_date
        ).first()

        if exists_student:
            flash('This student already exists!', 'warning')
            return render_template('student_add.html')


        image_url = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                image_url = url_for('static', filename=f'uploads/{filename}')

        try:
            student = Students(
                firstname=firstname,
                lastname=lastname,
                group=group,
                birth=birth_date,
                image=image_url
            )
            db.session.add(student)
            db.session.commit()
            flash('Student added successfully!', 'success')
            return redirect(url_for('student_detail', id=student.id))
        except IntegrityError:
            db.session.rollback()
            flash('Error adding student!', 'error')
            return render_template('student_add.html')

    return render_template('student_add.html')


@app.route('/student/update/<int:id>', methods=['GET', 'POST'])
def student_update(id):
    student = Students.query.get_or_404(id)

    if request.method == 'POST':
        firstname = request.form.get('firstname', '').strip().title()
        lastname = request.form.get('lastname', '').strip().title()
        group = request.form.get('group', '').strip().title() or None
        birth = request.form.get('birth', '')


        f_valid, f_msg = validate_name(firstname)
        l_valid, l_msg = validate_name(lastname)

        if not f_valid:
            flash(f_msg, 'warning')
            return render_template('student_update.html', student=student)

        if not l_valid:
            flash(l_msg, 'warning')
            return render_template('student_update.html', student=student)


        try:
            birth_date = datetime.strptime(birth, "%Y-%m-%d")
        except ValueError:
            flash('Invalid date format!', 'error')
            return render_template('student_update.html', student=student)


        exists_student = Students.query.filter_by(
            firstname=firstname,
            lastname=lastname,
            birth=birth_date
        ).filter(Students.id != id).first()

        if exists_student:
            flash('Another student with same data already exists!', 'warning')
            return render_template('student_update.html', student=student)


        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                student.image = url_for('static', filename=f'uploads/{filename}')

        try:
            student.firstname = firstname
            student.lastname = lastname
            student.group = group
            student.birth = birth_date
            db.session.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('student_detail', id=student.id))
        except IntegrityError:
            db.session.rollback()
            flash('Error updating student!', 'error')
            return render_template('student_update.html', student=student)

    return render_template('student_update.html', student=student)


@app.route('/student/delete/<int:id>')
def student_delete(id):
    student = Students.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)