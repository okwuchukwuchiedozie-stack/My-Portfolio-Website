from flask import Flask, render_template, redirect, url_for
from flask_wtf import FlaskForm
from flask_bootstrap import Bootstrap5
from wtforms import StringField, SubmitField
from flask_ckeditor import CKEditorField
import smtplib
from datetime import datetime
from wtforms.validators import DataRequired, Email
from flask import flash
import pandas as pd
from dotenv import load_dotenv
import os


load_dotenv()


app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")
bootstrap = Bootstrap5(app)

OWN_EMAIL = os.getenv("EMAIL")
OWN_PASSWORD = os.getenv("EMAIL_PASSWORD")


class ContactForm(FlaskForm):
    name = StringField(label='Name', validators=[DataRequired()])
    email = StringField(label='Email', validators=[DataRequired(), Email()])
    message = CKEditorField(label="Message", validators=[DataRequired()])
    send = SubmitField('Send...')


@app.context_processor
def inject_now():
    return {'now': datetime.now}


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/about')
def about():
    return render_template("about.html")


def send_email(name, email, message):
    email_message = f"Subject:New Message\n\nFrom: {name}\nEmail: {email}\nMessage:{message}"
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as connection:
            connection.login(OWN_EMAIL, OWN_PASSWORD)
            connection.sendmail(OWN_EMAIL, OWN_EMAIL, email_message)
    except TimeoutError:
        with smtplib.SMTP("smtp.gmail.com", 587) as connection:
            connection.starttls()
            connection.login(OWN_EMAIL, OWN_PASSWORD)
            connection.sendmail(OWN_EMAIL, OWN_EMAIL, email_message)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    contact_form = ContactForm()
    if contact_form.validate_on_submit():
        send_email(
            name=contact_form.name.data,
            email=contact_form.email.data,
            message=contact_form.message.data
        )
        flash("Thanks for your message! I'll be in touch shortly 😊", "success")
        return redirect(url_for('success'))

    return render_template('contact.html', form=contact_form)


def load_quotes():
    df = pd.read_csv("quotes.csv")
    return df["quotes"].tolist()


@app.route("/see-more")
def see_more():
    quotes = load_quotes()
    return render_template("see_more.html", quotes=quotes)


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)