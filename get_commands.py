#! python3
"Get commands from email for the motion detection program."
import imaplib
from email.header import decode_header
import re

from motion_options import MotionOptions
from send_email import MailOptions, send_text, get_email_config

from logger import logger

def process_commands(mail_options : MailOptions, motion_options : MotionOptions) -> None:
    """Process commands from emails, if any"""
    commands = fetch_commands(mail_options)
    if commands:
        logger.info("Processing commands: %s", commands)
        for command in commands:
            if command.lower() == "status":
                logger.info("Status command received.")
                send_text(mail_options, "Status information goes here.", None)
            elif command.lower() == "config":
                logger.info("Config command received.")
                send_text(mail_options, f"""
                    <h3>Motion detection configuration</h3>
                    <ul>
                        <li>threshold: {motion_options.threshold}</li>
                        <li>min_area: {motion_options.min_area}</li>
                        <li>image_save_dir: {motion_options.image_save_dir}</li>
                        <li>has_display: {motion_options.has_display}</li>
                        <li>image_delay_seconds: {motion_options.image_delay_seconds}</li>
                        <li>time_limit_minutes: {motion_options.time_limit_minutes}</li>
                        <li>min_hour: {motion_options.min_hour}</li>
                        <li>max_hour: {motion_options.max_hour}</li>
                        <li>command_polling_minutes: {motion_options.command_polling_minutes}</li>
                    </ul>

                    <h3>Email configuration</h3>
                    <ul>
                        <li>username: {mail_options.username}</li>
                        <li>to_email: {mail_options.to_email}</li>
                        <li>from_email: {mail_options.from_email}</li>
                        <li>subject: {mail_options.subject}</li>
                        <li>message: {mail_options.message}</li>
                        <li>smtp_server: {mail_options.smtp_server}</li>
                        <li>smtp_port: {mail_options.smtp_port}</li>
                        <li>delete_commands: {mail_options.delete_commands}</li>
                        <li>command_keyword: {mail_options.command_keyword}</li>
                    </ul>
                """, None)
            else:
                send_text(mail_options, f"""
                    <p>Command '{command}' received.</p>
                    <p>Send the following subject lines to {mail_options.username} to control the Cat Watcher:</p>
                    <ul>
                        <li>{mail_options.command_keyword} help - send this</li>
                        <li>{mail_options.command_keyword} status - send current status (motions detected, etc)</li>
                        <li>{mail_options.command_keyword} config - send current configuration, all config values, time</li>
                        <li>{mail_options.command_keyword} send - send an image immediately</li>
                        <li>{mail_options.command_keyword} restart - restart the program</li>
                        <li>{mail_options.command_keyword} set email_to email[,email] - set list of emails to notify</li>
                        <li>{mail_options.command_keyword} set email_subject subject set email subject</li>
                        <li>{mail_options.command_keyword} set email_polling_minutes N] - how often to check email for commands</li>
                        <li>{mail_options.command_keyword} set image_delay_seconds N - set delay between images</li>
                        <li>{mail_options.command_keyword} set time_limit_minutes N - set time limit for monitoring</li>
                        <li>{mail_options.command_keyword} set min_hour N - set active monitoring hours</li>
                        <li>{mail_options.command_keyword} set max_hour N - set active monitoring hours</li>
                    </ul>
                """, None)
                if command.lower() != "help":
                    logger.info("Unknown or unimplemented command: %s", command)
    else:
        logger.info("No commands found in emails.")

def fetch_commands(mail_options : MailOptions) -> list[str] | None:
    """Check email for messages from sender_email"""
    try:
        with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(mail_options.username, mail_options.password)
            imap.select("INBOX")

            # Search for emails from the first sender in the to_mail list
            # with the command keyword in the subject
            from_email = mail_options.to_email.split(',')[0]
            status, messages = imap.search(None,
                                           'FROM', from_email,
                                           'SUBJECT', mail_options.command_keyword)
            logger.info("Search status: %s, messages: %s", status, messages)

            # make an empty list of strings
            commands = []

            # IMap tutorial https://www.atmail.com/blog/imap-commands/
            if messages[0]:
                email_ids = messages[0].split()
                logger.debug("\nFound %d email(s) for: %s from: %s",
                             len(email_ids), mail_options.username, from_email)

                for email_id in email_ids:
                    status, msg_data = imap.fetch(email_id, '(BODY[HEADER.FIELDS (Subject)])')
                    logger.debug("Msg_data: %s", msg_data)
                    logger.debug("Msg_data[0]: %s", msg_data[0])
                    logger.debug("Msg_data[0][1]: %s", msg_data[0][1])
                    subject_line = msg_data[0][1].decode()
                    logger.debug("Decoded subject line: %s", subject_line.strip())
                    # t = subject_line.split("Subject: ")[1].strip()
                    # logger.debug("Subject >%s<", t) # this has the text of the subject
                    (subject_text, _) = decode_header(
                        subject_line.split("Subject: ")[1].strip() if "Subject:" in subject_line
                        else "No subject")[0]
                    if isinstance(subject_text, bytes):
                        subject_text = subject_text.decode()
                    logger.debug("  - >%s<", subject_text)

                    pattern = rf"{re.escape(mail_options.command_keyword)}\s*(\w+)"
                    match = re.search(pattern, subject_text, re.IGNORECASE)
                    if match:
                        command = match.group(1)
                        logger.debug("  - Extracted command: %s", command)
                        commands.append(command)

                    if mail_options.delete_commands:
                        # Delete the email
                        imap.store(email_id, '+FLAGS', '\\Deleted')
                        logger.debug("  - Marked for deletion")

                        # Permanently delete marked emails
                        imap.expunge()
                        logger.info("Deleted %d email(s)", len(email_ids))

                if commands:
                    logger.info("Commands extracted from emails: %s", commands)
                    return commands

            else:
                logger.info("No emails found for with subject '%s' for %s from %s",
                            mail_options.command_keyword, mail_options.username, from_email)


    except Exception:  # pylint: disable=W0703
        logger.exception("Failed to check email")

    return None

if __name__ == "__main__":
    mail = get_email_config()
    motion = MotionOptions.get_motion_options()
    process_commands(mail, motion)
