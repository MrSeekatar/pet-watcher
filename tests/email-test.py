#! python3
import configparser
import smtplib
import imaplib
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header

config = configparser.ConfigParser()
config.read('../email.ini')
mail_config = config['email']
if mail_config is None:
    print('Email configuration not found in email.ini')
    exit(1)

sender_email = mail_config.get('username')
receiver_email = mail_config.get('to')
app_password = mail_config.get('password')

if (not sender_email or not receiver_email or not app_password):
    print("Must set values in email.ini. See doc")
    exit(9)

def send_test_email(subject: str = None, to: str = None):
    """ test sending an email to the configured address using the configured app password """
    # Email content
    if subject is None:
        subject = "Test Email from Python"
    body = "This is a test email sent from Python using an app-specific password."
    to = receiver_email if to is None else to

    # Create the email
    message = MIMEMultipart()
    message["From"] = "Cat Watcher"
    message["To"] = to
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    # Send the email
    try:
        # Connect to Gmail's SMTP server
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()  # Secure the connection
            server.login(sender_email, app_password)  # Log in with the app password
            server.sendmail(sender_email, to, message.as_string())

        print(f"Email sent successfully to {to}!")
    except Exception as e:
        print(f"Failed to send email: {e} to {to}")

delete_emails = False

def check_emails_from_catwatcher():
    """Check email for messages from sender_email"""
    try:
        with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(sender_email, app_password)
            imap.select("INBOX")

            # Search for emails
            # status, messages = imap.search(None, 'FROM', receiver_email, 'SUBJECT', 'Petwatcher:')
            status, messages = imap.search(None, 'SUBJECT', 'Petwatcher:')
            print(f"Search status: {status}, messages: {messages}")

            # make an empty list of strings
            commands = []

            # IMap tutorial https://www.atmail.com/blog/imap-commands/
            if messages[0]:
                email_ids = messages[0].split()
                print(f"\nFound {len(email_ids)} email(s) from sender_email:", sender_email)

                for email_id in email_ids:
                    status, msg_data = imap.fetch(email_id, '(BODY[HEADER.FIELDS (Subject)])')
                    print(f"Msg_data: {msg_data}")
                    print(f"Msg_data[0]: {msg_data[0]}")
                    print(f"Msg_data[0][1]: {msg_data[0][1]}")
                    subject_line = msg_data[0][1].decode()
                    print("Decoded subject line:", subject_line.strip())
                    t = subject_line.split("Subject: ")[1].strip()
                    print(f"Subject >{t}<") # this has the text of the subject
                    (subject_text, _) = decode_header(subject_line.split("Subject: ")[1].strip() if "Subject:" in subject_line else "No subject")[0]
                    if isinstance(subject_text, bytes):
                        subject_text = subject_text.decode()
                    print(f"  - >{subject_text}<")

                    import re
                    match = re.search(r'Petwatcher:\s*(\w+)', subject_text, re.IGNORECASE)
                    if match:
                        command = match.group(1)
                        print(f"  - Extracted command: {command}")
                        commands.append(command)

                    if (delete_emails):
                        # Delete the email
                        imap.store(email_id, '+FLAGS', '\\Deleted')
                        print("  - Marked for deletion")

                        # Permanently delete marked emails
                        imap.expunge()
                        print(f"\nDeleted {len(email_ids)} email(s)")

                if commands:
                    print(f"\nCommands extracted from emails: {commands}")
                    return commands

            else:
                print(f"\nNo emails found for with subject 'Petwatcher:' for {sender_email}")


    except Exception as e:
        import traceback
        print(f"Failed to check email: {e}")
        traceback.print_exc()

    return None

if __name__ == "__main__":
    send_test_email(sys.argv[1] if len(sys.argv) > 1 else None, sender_email)
    print( "Check emails got ", str(check_emails_from_catwatcher()) )
