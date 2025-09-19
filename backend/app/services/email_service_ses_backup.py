import aiosmtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config.settings import SMTP_SERVER, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, FROM_EMAIL

logger = logging.getLogger(__name__)

class EmailService:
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
        Send password to user via Amazon SES
        """
        if not self.ses_client:
            logger.error("SES client not initialized")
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
                
                .social-links a {{
                    display: inline-block;
                    margin: 0 8px;
                    padding: 8px;
                    border-radius: 50%;
                    background: #f8f9fa;
                    transition: all 0.3s ease;
                }}
                
                .social-links a:hover {{
                    background: #7B68EE;
                    transform: translateY(-2px);
                }}
            </style>
        </head>
        <body style="margin: 0; padding: 20px; background: #f8f9fa; font-family: 'Inter', Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.1), 0 1px 8px rgba(0,0,0,0.1); border: 1px solid rgba(0,0,0,0.05);">
                <!-- Header Section -->
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center; position: relative;">
                    <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: radial-gradient(circle at 30% 50%, rgba(255,255,255,0.1) 0%, transparent 50%), radial-gradient(circle at 70% 80%, rgba(255,255,255,0.08) 0%, transparent 40%); opacity: 0.6;"></div>
                    <div style="position: relative; z-index: 2;">
                        <h1 style="color: white; margin: 0 0 10px 0; font-size: 32px; font-weight: 700; letter-spacing: -0.5px;">Welcome to NYZE</h1>
                        <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 16px; font-weight: 300;">Podcasts crafted uniquely for you</p>
                    </div>
                </div>
                
                <!-- Main Content -->
                <div style="padding: 40px 30px;">
                    <!-- Password Section -->
                    <div class="highlight-box" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 12px; color: white; text-align: center; margin-bottom: 30px; position: relative; overflow: hidden; border: 2px solid rgba(118, 75, 162, 0.3);">
                        <div style="position: absolute; top: -50%; left: -50%; width: 200%; height: 200%; background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);"></div>
                        <div style="position: relative; z-index: 2;">
                            <h2 style="margin: 0 0 20px 0; font-size: 24px; font-weight: 600;">🎉 Your Early Access is Ready!</h2>
                            <p style="margin: 0 0 20px 0; opacity: 0.95; font-size: 16px;">Here's your temporary password to get started:</p>
                            <div style="background: rgba(255,255,255,0.95); color: #333; padding: 20px; border-radius: 8px; font-family: 'Courier New', monospace; font-size: 20px; font-weight: bold; letter-spacing: 2px; border: 1px solid rgba(255,255,255,0.8); box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
                                {password}
                            </div>
                        </div>
                    </div>
                    
                    <!-- CTA Button -->
                    <div style="text-align: center; margin-bottom: 40px;">
                        <a href="https://app.nyze.live/" class="cta-button" style="background: linear-gradient(135deg, #7B68EE 0%, #9B59B6 100%); color: white; padding: 18px 40px; text-decoration: none; border-radius: 50px; font-weight: 600; font-size: 16px; display: inline-block;">
                            🚀 Get Started
                        </a>
                    </div>
                
                    <!-- Personal Message -->
                    <div style="margin-bottom: 30px;">
                        <p style="font-size: 16px; line-height: 1.6; color: #333; margin: 0 0 20px 0;">Hi there! 👋</p>
                        <p style="font-size: 16px; line-height: 1.6; color: #555; margin: 0 0 20px 0;">We're building NYZE for curious, time-starved minds like yours, and your feedback will play a huge role in shaping what comes next.</p>
                    </div>
                    
                    <!-- Feature Showcase -->
                    <div style="background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); padding: 30px; border-radius: 12px; margin: 30px 0; border-left: 4px solid #7B68EE; position: relative;">
                        <h3 style="margin: 0 0 20px 0; font-weight: 600; color: #333; font-size: 20px;">✨ What you can do with NYZE:</h3>
                        
                        <div style="display: grid; gap: 15px;">
                            <div style="display: flex; align-items: flex-start;">
                                <span class="feature-icon">✏️</span>
                                <div>
                                    <strong style="color: #333;">Smart Prompting:</strong>
                                    <span style="color: #666;"> Type anything like "Explain quantum computing like Joe Rogan interviewing Einstein"</span>
                                </div>
                            </div>
                            
                            <div style="display: flex; align-items: flex-start;">
                                <span class="feature-icon">⏱️</span>
                                <div>
                                    <strong style="color: #333;">Custom Duration:</strong>
                                    <span style="color: #666;"> From quick 5-minute insights to deep 20-minute explorations</span>
                                </div>
                            </div>
                            
                            <div style="display: flex; align-items: flex-start;">
                                <span class="feature-icon">🎤</span>
                                <div>
                                    <strong style="color: #333;">Multiple Speakers:</strong>
                                    <span style="color: #666;"> Solo narration or dynamic conversations between AI personalities</span>
                                </div>
                            </div>
                            
                            <div style="display: flex; align-items: flex-start;">
                                <span class="feature-icon">🎯</span>
                                <div>
                                    <strong style="color: #333;">Diverse Styles:</strong>
                                    <span style="color: #666;"> Educational, entertaining, documentary, interview, or debate formats</span>
                                </div>
                            </div>
                            
                            <div style="display: flex; align-items: flex-start;">
                                <span class="feature-icon">🌍</span>
                                <div>
                                    <strong style="color: #333;">Global Languages:</strong>
                                    <span style="color: #666;"> Write your prompt in any language, get podcasts in that language!</span>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Quick Start Guide -->
                    <div style="background: #fff8dc; border: 1px solid #f4d03f; padding: 25px; border-radius: 12px; margin: 30px 0;">
                        <h3 style="margin: 0 0 15px 0; color: #7B68EE; font-size: 18px; font-weight: 600;">🚀 Quick Start Guide:</h3>
                        <ol style="margin: 0; padding-left: 20px; color: #555; line-height: 1.7;">
                            <li><strong>Log in</strong> with your email and the password above</li>
                            <li><strong>Think of a topic</strong> you're curious about</li>
                            <li><strong>Write a creative prompt</strong> (the more specific, the better!)</li>
                            <li><strong>Customize</strong> your podcast length, style, and speakers</li>
                            <li><strong>Hit generate</strong> and grab a coffee ☕ (takes 2-5 minutes)</li>
                        </ol>
                    </div>
                    
                    <!-- Beta Feedback -->
                    <div style="margin: 30px 0; padding: 25px; background: linear-gradient(135deg, #e8f5e8 0%, #f0f8f0 100%); border-radius: 12px; border-left: 4px solid #28a745;">
                        <h3 style="margin: 0 0 15px 0; color: #28a745; font-size: 18px; font-weight: 600;">💬 Your Voice Matters</h3>
                        <p style="margin: 0 0 20px 0; color: #555; line-height: 1.6;">This is very much a work in progress, and I'd love to hear what works, what doesn't, and what would make NYZE truly yours. Every piece of feedback helps us build something amazing together!</p>
                        
                        <div style="text-align: center; margin-top: 20px;">
                            <a href="https://airtable.com/appux8NyK8Lp2O9kr/pagIaOAtKsQVxTfdW/form" target="_blank" style="background: #28a745; color: white; padding: 12px 24px; text-decoration: none; border-radius: 25px; font-weight: 500; font-size: 14px; display: inline-block; transition: all 0.3s ease; box-shadow: 0 3px 10px rgba(40, 167, 69, 0.3);">
                                📝 Share Your Feedback
                            </a>
                        </div>
                    </div>
                    <!-- Footer Section -->
                    <div style="border-top: 2px solid #f1f3f4; padding-top: 30px; margin-top: 40px;">
                        <!-- Signature -->
                        <div style="margin-bottom: 25px;">
                            <p style="margin: 0 0 15px 0; color: #333; font-size: 16px; line-height: 1.6;">
                                Talk soon,<br>
                                <strong style="color: #7B68EE;">Saurabh</strong><br>
                                <span style="color: #666; font-size: 14px;">Founder & Chief Curiosity Officer, NYZE</span>
                            </p>
                        </div>
                        
                        <!-- Contact Info -->
                        <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: center;">
                            <p style="margin: 0 0 10px 0; color: #666; font-size: 14px;">💬 Questions? I'm here to help! Just respond to this mail.</p>
                        </div>
                        
                        <!-- Disclaimer -->
                        <div style="border-top: 1px solid #eee; padding-top: 20px; margin-top: 25px;">
                            <p style="margin: 0; font-size: 12px; color: #999; text-align: center; line-height: 1.5;">
                                If you didn't request this account, please ignore this email.<br>
                                This email was sent to you because you signed up for early access to NYZE.
                            </p>
                            <p style="margin: 10px 0 0 0; font-size: 11px; color: #ccc; text-align: center;">
                                © 2025 NYZE. All rights reserved.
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
        Ask, listen, & learn with your AI Curator
        
        Your account is ready! You can now sign in using your email and the password below:
        
        Password: {password}
        
        Sign in at: https://app.nyze.live/login
        
        What's Next?
        - Sign in with your email and password
        - Start creating personalized podcasts
        - Explore our AI-powered content generation
        
        Keep your password secure! You can change it after signing in.
        
        If you didn't request this account, please ignore this email.
        """

        try:
            response = self.ses_client.send_email(
                Source=f'"Saurabh from Nyze" <{FROM_EMAIL}>',
                Destination={
                    'ToAddresses': [to_email]
                },
                Message={
                    'Subject': {
                        'Data': subject,
                        'Charset': 'UTF-8'
                    },
                    'Body': {
                        'Text': {
                            'Data': text_body,
                            'Charset': 'UTF-8'
                        },
                        'Html': {
                            'Data': html_body,
                            'Charset': 'UTF-8'
                        }
                    }
                }
            )
            
            logger.info(f"Password email sent successfully to {to_email}. MessageId: {response['MessageId']}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending email to {to_email}: {str(e)}")
            return False

# Global email service instance
email_service = EmailService()
