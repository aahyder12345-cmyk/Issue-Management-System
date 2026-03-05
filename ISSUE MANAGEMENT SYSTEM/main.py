from flask import Flask,render_template,redirect,request,session
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.secret_key = "supersecretkey"

# <---------------------------->
# DATABASE CONFIGURATION
# <---------------------------->
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# <---------------------------->
# USER MODEL
# <---------------------------->
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(20), nullable=False)

    # Relationship
    issues = db.relationship('Issue', backref='user', lazy=True)

# ----------------------------
# ISSUE MODEL
# ----------------------------
class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default="Pending")

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# ----------------------------
# CREATE DATABASE
# ----------------------------
with app.app_context():
    db.create_all()
    
@app.route('/')
def home():

    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/userabout')
def aboutu():
    return render_template("userabout.html")


@app.route('/adminabout')
def abouta():
    return render_template("adminabout.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["textname"]
        email = request.form["textemail"]
        password = request.form["textpassword"]
        mobile = request.form["textmobile"]

        new_user = User(
            name=name,
            email=email,
            password=password,
            mobile=mobile
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        email = request.form["textemail"]
        password = request.form["textpassword"]
        role = request.form["role"]

        # Default Admin
        if email == "admain@gmail.com" and password == "135951" and role == "admin":
            session["admin"] = True
            return redirect("/admin")

        user = User.query.filter_by(email=email, password=password).first()

        if user and role == "user":
            session["user_id"] = user.id
            return redirect("/user")

        return "Invalid Credentials"

    return render_template("login.html")

@app.route('/user')
def user():
    return render_template("user.html")


@app.route("/issue")
def issue_form():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("issue.html")


@app.route("/submit_issue", methods=["POST"])
def submit_issue():

    if "user_id" not in session:
        return redirect("/login")

    title = request.form["complaint_title"]
    description = request.form[("complaint_description")]

    new_issue = Issue(
        title=title,
        description=description,
        user_id=session["user_id"]
    )

    db.session.add(new_issue)
    db.session.commit()

    return redirect("/userread")




@app.route('/admin')
def admin():
    return render_template("/admin.html")

@app.route("/track")
def track_issues():

    if "admin" not in session:
        return redirect("/login")

    issues = Issue.query.order_by(Issue.id.desc()).all()  # show latest first
    return render_template("track.html", issues=issues)

@app.route("/userread")
def user_read():

    if "user_id" not in session:
        return redirect("/login")

    issues = Issue.query.filter_by(user_id=session["user_id"]).all()

    return render_template("userread.html", issues=issues)

@app.route("/update_issue/<int:issue_id>", methods=["POST"])
def update_issue(issue_id):

    if "admin" not in session:
        return redirect("/login")

    issue = Issue.query.get_or_404(issue_id)
    new_status = request.form.get("status")
    issue.status = new_status
    db.session.commit()

    return redirect("/track")

app.run(debug=True)