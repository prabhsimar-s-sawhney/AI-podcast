import aiosmtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config.settings import SMTP_SERVER, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, FROM_EMAIL

logger = logging.getLogger(__name__)

class GmailEmailService:
    def __init__(self):
        """Initialize the Gmail SMTP email service"""
        self.smtp_server = SMTP_SERVER
        self.smtp_port = SMTP_PORT
        self.username = SMTP_USERNAME
        self.password = SMTP_PASSWORD
        self.from_email = FROM_EMAIL
        
        # Validate configuration
        if not all([self.smtp_server, self.smtp_port, self.username, self.password, self.from_email]):
            logger.warning("Gmail SMTP configuration is incomplete. Check environment variables.")

    async def send_password_email(self, to_email: str, password: str) -> bool:
        """
        Send password to user via Gmail SMTP
        """
        if not all([self.username, self.password, self.from_email]):
            logger.error("Gmail SMTP configuration is incomplete")
            return False

        subject = "Welcome to NYZE - Your Account Password"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Welcome to NYZE</title>
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
                
                .highlight-box {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    animation: shimmer 3s ease-in-out infinite;
                }}
                
                @keyframes shimmer {{
                    0%, 100% {{ opacity: 1; }}
                    50% {{ opacity: 0.9; }}
                }}
                
                .feature-icon {{
                    font-size: 20px;
                    margin-right: 8px;
                }}
                
                .cta-button {{
                    transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(123, 104, 238, 0.3);
                }}
                
                .cta-button:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 6px 20px rgba(123, 104, 238, 0.4);
                }}
            </style>
        </head>
        <body style="margin: 0; padding: 20px; background: #f8f9fa; font-family: 'Inter', Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.1);">
                <!-- Header Section -->
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center;">
                    <h1 style="color: white; margin: 0 0 10px 0; font-size: 32px; font-weight: 700;">Welcome to NYZE</h1>
                    <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 16px;">Podcasts crafted uniquely for you</p>
                </div>
                
                <!-- Main Content -->
                <div style="padding: 40px 30px;">
                    <!-- Password Section -->
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 12px; color: white; text-align: center; margin-bottom: 30px;">
                        <h2 style="margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">🎉 Your Early Access is Ready!</h2>
                        <p style="margin: 0 0 20px 0; opacity: 0.95; font-size: 16px;">Here's your temporary password to get started:</p>
                        <div style="background: rgba(255,255,255,0.95); color: #333; padding: 20px; border-radius: 8px; font-family: 'Courier New', monospace; font-size: 20px; font-weight: bold; letter-spacing: 2px;">
                            {password}
                        </div>
                    </div>
                    
                    <!-- CTA Button -->
                    <div style="text-align: center; margin-bottom: 40px;">
                        <a href="https://app.nyze.live/" style="background: linear-gradient(135deg, #7B68EE 0%, #9B59B6 100%); color: white; padding: 18px 40px; text-decoration: none; border-radius: 50px; font-weight: 600; font-size: 16px; display: inline-block;">
                            🚀 Get Started
                        </a>
                    </div>
                
                    <!-- Personal Message -->
                    <div style="margin-bottom: 30px;">
                        <p style="font-size: 16px; line-height: 1.6; color: #333; margin: 0 0 20px 0;">Hi there! 👋</p>
                        <p style="font-size: 16px; line-height: 1.6; color: #555; margin: 0 0 20px 0;">We're building NYZE for curious minds like yours. Your feedback will help shape what comes next!</p>
                    </div>
                    
                    <!-- Quick Start Guide -->
                    <div style="background: #fff8dc; border: 1px solid #f4d03f; padding: 25px; border-radius: 12px; margin: 30px 0;">
                        <h3 style="margin: 0 0 15px 0; color: #7B68EE; font-size: 18px; font-weight: 600;">🚀 Quick Start Guide:</h3>
                        <ol style="margin: 0; padding-left: 20px; color: #555; line-height: 1.7;">
                            <li><strong>Log in</strong> with your email and the password above</li>
                            <li><strong>Think of a topic</strong> you're curious about</li>
                            <li><strong>Write a creative prompt</strong> (the more specific, the better!)</li>
                            <li><strong>Customize</strong> your podcast length and style</li>
                            <li><strong>Hit generate</strong> and grab a coffee ☕ (takes 2-5 minutes)</li>
                        </ol>
                    </div>
                    
                    <!-- Footer -->
                    <div style="border-top: 2px solid #f1f3f4; padding-top: 30px; margin-top: 40px;">
                        <p style="margin: 0 0 15px 0; color: #333; font-size: 16px;">
                            Talk soon,<br>
                            <strong style="color: #7B68EE;">Saurabh</strong><br>
                            <span style="color: #666; font-size: 14px;">Founder, NYZE</span>
                        </p>
                        
                        <div style="text-align: center; margin: 20px 0;">
                            <p style="margin: 0; font-size: 12px; color: #999;">
                                If you didn't request this account, please ignore this email.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        Welcome to NYZE - Podcasts Crafted Uniquely for You
        
        Your account is ready! You can now sign in using your email and the password below:
        
        Password: {password}
        
        Sign in at: https://app.nyze.live/
        
        What's Next?
        - Sign in with your email and password
        - Start creating personalized podcasts
        - Explore our AI-powered content generation
        
        Keep your password secure! You can change it after signing in.
        
        If you didn't request this account, please ignore this email.
        """

        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f'"Saurabh from Nyze" <{self.from_email}>'
            message["To"] = to_email

            # Create text and HTML parts
            text_part = MIMEText(text_body, "plain", "utf-8")
            html_part = MIMEText(html_body, "html", "utf-8")

            # Add parts to message
            message.attach(text_part)
            message.attach(html_part)

            # Send email using aiosmtplib
            await aiosmtplib.send(
                message,
                hostname=self.smtp_server,
                port=self.smtp_port,
                start_tls=True,
                username=self.username,
                password=self.password,
            )
            
            logger.info(f"Password email sent successfully to {to_email} via Gmail SMTP")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False

# Global email service instance
gmail_email_service = GmailEmailService()
