import React from 'react';
import { Container, Paper, Typography, Box, Button } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import '../styles/FuturisticBackground.css';

export default function PrivacyPolicy() {
  const navigate = useNavigate();

  return (
    <Box className="futuristic-background">
      <Container maxWidth="md" sx={{ py: 4, px: 2 }}>
        <Paper 
          elevation={24} 
          className="glass-card" 
          sx={{ p: 4, borderRadius: 3 }}
        >
          <Box sx={{ mb: 3 }}>
            <Button
              startIcon={<ArrowBackIcon />}
              onClick={() => navigate(-1)}
              className="futuristic-button"
              variant="outlined"
              sx={{ mb: 2 }}
            >
              Back
            </Button>
            
            <Typography 
              variant="h4" 
              component="h1" 
              gutterBottom 
              className="futuristic-text-primary"
              sx={{ textAlign: 'center', mb: 4 }}
            >
              Privacy Policy
            </Typography>
            
            <Typography variant="body2" className="futuristic-text-secondary" sx={{ mb: 4, textAlign: 'center' }}>
              Last updated: {new Date().toLocaleDateString()}
            </Typography>
          </Box>

          <Box sx={{ '& h6': { mb: 2, mt: 3 }, '& p': { mb: 2 } }}>
            <Typography variant="h6" className="futuristic-text-primary">
              1. Introduction
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              NYZE ("we," "our," or "us") is committed to protecting your privacy. This Privacy Policy explains how we collect, 
              use, disclose, and safeguard your information when you use our AI-powered podcast generation service.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              2. Information We Collect
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              <strong>Personal Information:</strong>
              <br />• Email address (required for account creation)
              <br />• Payment information (processed securely through third-party providers)
              <br />• Account preferences and settings
              <br /><br />
              <strong>Usage Data:</strong>
              <br />• Podcast prompts and generation requests
              <br />• Generated content metadata
              <br />• Service usage patterns and analytics
              <br />• Device information and IP addresses
              <br />• Browser type and operating system
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              3. How We Use Your Information
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We use the collected information to:
              <br />• Provide and maintain our AI podcast generation service
              <br />• Process your requests and generate personalized content
              <br />• Manage your account and billing
              <br />• Improve our AI models and service quality
              <br />• Send important service updates and notifications
              <br />• Analyze usage patterns to enhance user experience
              <br />• Prevent fraud and ensure service security
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              4. AI Processing and Content Generation
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              Your prompts and requests are processed by our AI systems to generate personalized podcast content. 
              We may use aggregated and anonymized data to improve our AI models, but we do not share your specific 
              prompts or generated content with third parties without your consent.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              5. Data Sharing and Disclosure
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We do not sell, trade, or rent your personal information to third parties. We may share your information only in these circumstances:
              <br />• With your explicit consent
              <br />• To comply with legal obligations or valid legal requests
              <br />• To protect our rights, property, or safety, or that of our users
              <br />• With service providers who assist in operating our service (under strict confidentiality agreements)
              <br />• In connection with a business transfer or acquisition
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              6. Data Security
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We implement appropriate technical and organizational security measures to protect your personal information 
              against unauthorized access, alteration, disclosure, or destruction. This includes:
              <br />• Encryption of data in transit and at rest
              <br />• Regular security assessments and updates
              <br />• Access controls and authentication measures
              <br />• Secure payment processing through certified providers
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              7. Data Retention
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We retain your personal information only as long as necessary to provide our services and comply with legal obligations. 
              Generated podcast content is typically stored for a reasonable period to allow you to access your content. 
              You may request deletion of your data, subject to certain legal and operational requirements.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              8. Your Rights and Choices
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              Depending on your jurisdiction, you may have the following rights:
              <br />• Access to your personal information
              <br />• Correction of inaccurate data
              <br />• Deletion of your personal information
              <br />• Portability of your data
              <br />• Opt-out of certain data processing activities
              <br />• Object to processing based on legitimate interests
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              9. Cookies and Tracking Technologies
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We use cookies and similar tracking technologies to enhance your experience, analyze usage patterns, 
              and maintain your session. You can control cookie settings through your browser, but disabling cookies 
              may affect some service functionality.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              10. Third-Party Services
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              Our service may integrate with third-party services for payment processing, analytics, and other functionality. 
              These third parties have their own privacy policies, and we encourage you to review them. We are not responsible 
              for the privacy practices of third-party services.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              11. International Data Transfers
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              Your information may be transferred to and processed in countries other than your own. We ensure that such 
              transfers comply with applicable privacy laws and implement appropriate safeguards to protect your information.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              12. Children's Privacy
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              Our service is not intended for children under 13 years of age. We do not knowingly collect personal information 
              from children under 13. If we become aware that we have collected such information, we will take steps to delete it promptly.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              13. Changes to This Privacy Policy
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              We may update this Privacy Policy from time to time. We will notify you of any material changes by posting 
              the new Privacy Policy on our website and updating the "Last updated" date. Your continued use of the service 
              after such changes constitutes acceptance of the updated policy.
            </Typography>

            <Typography variant="h6" className="futuristic-text-primary">
              14. Contact Us
            </Typography>
            <Typography variant="body1" className="futuristic-text-secondary">
              If you have questions about this Privacy Policy or our privacy practices, please contact us at:
              <br />Email: s@nyze.live
              <br />Address: Address: LG, Diamond District, Domlur, Bangalore, Karnataka 560071, India
              <br /><br />
              For data protection inquiries in the EU, you may also contact our Data Protection Officer at: s@nyze.live
            </Typography>
          </Box>
        </Paper>
      </Container>
    </Box>
  );
}
