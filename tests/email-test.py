#! python3
import smtplib
import imaplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header

# Sender and receiver details
sender_email = os.getenv("mail_username")
receiver_email = os.getenv("mail_to")
app_password = os.getenv("mail_appKey")

if (not sender_email or not receiver_email or not app_password):
    print("Must set env vars. See doc")
    exit(9)

def send_test_email():
    # Email content
    subject = "Test Email from Python"
    body = "This is a test email sent from Python using an app-specific password."

    # Create the email
    message = MIMEMultipart()
    message["From"] = "Cat Watcher"
    message["To"] = receiver_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    # Send the email
    try:
        # Connect to Gmail's SMTP server
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()  # Secure the connection
            server.login(sender_email, app_password)  # Log in with the app password
            server.sendmail(sender_email, receiver_email, message.as_string())

        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

def check_emails_from_catwatcher():
    # Check email for messages from sender_email
    try:
        with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(sender_email, app_password)
            imap.select("INBOX")

            # Search for emails
            status, messages = imap.search(None, 'FROM', receiver_email, 'SUBJECT', 'Petwatcher:')

            # IMap tutorial https://www.atmail.com/blog/imap-commands/
            if messages[0]:
                email_ids = messages[0].split()
                print(f"\nFound {len(email_ids)} email(s) from receiver_email:", receiver_email)

                for email_id in email_ids:
                    status, msg_data = imap.fetch(email_id, '(BODY[HEADER.FIELDS (Subject)])')
                    print(f"Msg_data: {msg_data}")
                    print(f"Msg_data[0]: {msg_data[0]}")
                    print(f"Msg_data[0][1]: {msg_data[0][1]}")
                    subject_line = msg_data[0][1].decode()
                    print("Decoded subject line:", subject_line.strip())
                    t = subject_line.split("Subject: ")[1].strip()
                    print(f"Subject >{t}<") # this has the text of the subject
                    subject_text = decode_header(subject_line.split("Subject: ")[1].strip() if "Subject:" in subject_line else "No subject")[0]
                    if isinstance(subject_text, bytes):
                        subject_text = subject_text.decode()
                    print(f"  - {subject_text}")

                    # Delete the email
                    imap.store(email_id, '+FLAGS', '\\Deleted')
                    print(f"  - Marked for deletion")

                # Permanently delete marked emails
                imap.expunge()
                print(f"\nDeleted {len(email_ids)} email(s)")

            else:
                print("\nNo emails found from receiver_email", receiver_email)

    except Exception as e:
        import traceback
        print(f"Failed to check email: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    # send_test_email()
    check_emails_from_catwatcher()
