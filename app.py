from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mail import Mail, Message
import os
import re

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = 'forgenerate372@gmail.com'

mail = Mail(app)

# In-memory storage for demonstration (replace with database in production)
registrations = []

def validate_email(email):
    """Simple email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def send_confirmation_email(user_data):
    """Send confirmation email to the user"""
    try:
        msg = Message(
            subject='🎉 Roblox Robux Giveaway - Registration Confirmed!',
            recipients=[user_data['email']],
            html=f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #1a1a1a; color: #ffffff; padding: 20px; border-radius: 10px;">
                <h1 style="color: #00ff88; text-align: center; font-size: 28px; margin-bottom: 20px;">🎉 Registration Confirmed!</h1>
                
                <div style="background-color: #2a2a2a; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h2 style="color: #ffffff; margin-top: 0;">Hello {user_data['full_name']}!</h2>
                    <p style="font-size: 16px; line-height: 1.6;">Thank you for entering our <strong>1,000 Robux Giveaway</strong>!</p>
                    
                    <div style="background-color: #1a1a1a; padding: 15px; border-radius: 5px; margin: 15px 0;">
                        <h3 style="color: #00ff88; margin-top: 0;">Your Registration Details:</h3>
                        <p><strong>Full Name:</strong> {user_data['full_name']}</p>
                        <p><strong>Roblox Username:</strong> {user_data['roblox_username']}</p>
                        <p><strong>Email:</strong> {user_data['email']}</p>
                    </div>
                    
                    <div style="background-color: #ff6b35; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="color: #ffffff; margin-top: 0;">⚠️ Important - Verification Required</h3>
                        <p style="margin-bottom: 0;">To complete your entry, you must complete the verification step. Please check your account for further instructions.</p>
                    </div>
                    
                    <div style="text-align: center; margin: 25px 0;">
                        <div style="background-color: #00ff88; color: #000000; padding: 15px; border-radius: 5px; display: inline-block;">
                            <h2 style="margin: 0; font-size: 24px;">🏆 4 Winners • 1,000 Robux Each</h2>
                        </div>
                    </div>
                    
                    <p style="font-size: 14px; color: #cccccc; text-align: center; margin-top: 30px;">
                        Good luck in the giveaway! Winners will be announced soon.
                    </p>
                </div>
            </div>
            """
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Get form data
        full_name = request.form.get('full_name', '').strip()
        roblox_username = request.form.get('roblox_username', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validation
        errors = []
        
        if not full_name:
            errors.append('Full name is required')
        elif len(full_name) < 2:
            errors.append('Full name must be at least 2 characters long')
            
        if not roblox_username:
            errors.append('Roblox username is required')
        elif len(roblox_username) < 3:
            errors.append('Roblox username must be at least 3 characters long')
            
        if not email:
            errors.append('Email is required')
        elif not validate_email(email):
            errors.append('Please enter a valid email address')
        
        # Check if email already registered
        if any(reg['email'].lower() == email.lower() for reg in registrations):
            errors.append('This email is already registered for the giveaway')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('index.html')
        
        # Store registration data
        user_data = {
            'full_name': full_name,
            'roblox_username': roblox_username,
            'email': email
        }
        
        registrations.append(user_data)
        
        # Send confirmation email
        email_sent = send_confirmation_email(user_data)
        
        # Print to console for demonstration
        print(f"New registration: {user_data}")
        print(f"Total registrations: {len(registrations)}")
        
        return redirect(url_for('success', name=full_name, email_sent=email_sent))
    
    return render_template('index.html')

@app.route('/success')
def success():
    name = request.args.get('name', 'User')
    email_sent = request.args.get('email_sent', 'false') == 'True'
    return render_template('success.html', name=name, email_sent=email_sent)

@app.route('/admin/registrations')
def admin_registrations():
    """Simple admin view to see all registrations"""
    return f"""
    <h1>Total Registrations: {len(registrations)}</h1>
    <ul>
    {''.join([f'<li>{reg["full_name"]} ({reg["roblox_username"]}) - {reg["email"]}</li>' for reg in registrations])}
    </ul>
    """

if __name__ == '__main__':
    app.run(debug=True, port=5000)
