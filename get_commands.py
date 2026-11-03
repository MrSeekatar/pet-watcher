#! python3
"Get commands from email for the motion detection program."
import imaplib
from email.header import decode_header
from collections import deque
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import time

from motion_options import MotionOptions, MotionStatus
from send_email import MailOptions, send_text, get_email_config

from logger import logger

def process_commands(mail_options : MailOptions,
                     motion_options : MotionOptions,
                     status : MotionStatus) -> None:
    """Process commands from emails, if any"""
    commands = fetch_commands(mail_options)
    if commands:
        logger.info("Processing commands: %s", commands)
        for command in commands:
            logger.info("'%s' command received.", command)
            if command.lower() == "status":
                process_status_command(mail_options, status)
            elif command.lower() == "config":
                process_config_command(mail_options, motion_options)
            elif command.lower() == "logs":
                process_logs_command(mail_options)
            else:
                process_help_command(command, mail_options)
    else:
        logger.info("No commands found in emails.")

def process_help_command(command : str, mail_options : MailOptions):
    "Send help information in an email"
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

def process_logs_command(mail_options: MailOptions) -> None:
    """Email the last 200 lines of the application log."""
    log_path = Path(mail_options.log_file_name)
    if not log_path.exists():
        logger.error("Log file %s does not exist.", log_path)
        send_text(mail_options, "<p>Log file does not exist.</p>", None)
        return
    try:
        with log_path.open("r", encoding="utf-8", errors="replace") as log_file:
            last_lines = deque(log_file, maxlen=mail_options.log_file_line_limit)
    except OSError:
        logger.exception("Could not read log file %s", log_path)
        send_text(mail_options, "<p>Could not read the application log.</p>", None)
        return

    with TemporaryDirectory(prefix="pet-watcher-logs-") as temp_dir:
        attachment_path = Path(temp_dir) / "log.txt"
        attachment_path.write_text("".join(last_lines), encoding="utf-8")
        modified_at = datetime.fromtimestamp(log_path.stat().st_mtime).astimezone()
        formatted_modified_at = modified_at.strftime("%Y-%m-%d %H:%M:%S %Z")

        send_text(mail_options, f"""
            <p>The {len(last_lines)} most recent lines of the log file are attached. It was last modified at {formatted_modified_at}</p>
            """, str(attachment_path))

def process_logs_command_inline(mail_options: MailOptions) -> None:
    """Email the last 200 lines of the application log."""
    log_path = Path(mail_options.log_file_name)
    if not log_path.exists():
        logger.error("Log file %s does not exist.", log_path)
        send_text(mail_options, "<p>Log file does not exist.</p>", None)
        return

    try:
        with log_path.open("r", encoding="utf-8", errors="replace") as log_file:
            last_lines = deque(log_file, maxlen=mail_options.log_file_line_limit)
        modified_at = datetime.fromtimestamp(log_path.stat().st_mtime).astimezone()
        formatted_modified_at = modified_at.strftime("%Y-%m-%d %H:%M:%S %Z")
        send_text(mail_options, f"""
            <p>The {len(last_lines)} most recent lines of the log file, last modified {formatted_modified_at}:</p>
            <hr>
            <pre style="white-space: pre-wrap; font-family: monospace;">
            {''.join(last_lines)}
            </pre>
            """,
            None)
    except OSError:
        logger.exception("Could not read log file %s", log_path)
        send_text(mail_options, "<p>Could not read the application log.</p>", None)
        return


def process_status_command(mail_options : MailOptions, status : MotionStatus):
    "Send the current status in an email"
    last_send_time = (
        time.strftime("%Y-%m-%d %H:%M:%S %Z", status.last_send_timestamp)
        if status.last_send_timestamp else "N/A"
    )
    minutes_since_last_send = (
        int((time.time() - time.mktime(status.last_send_timestamp)) // 60)
        if status.last_send_timestamp else "N/A"
    )
    send_text(mail_options, f"""
        <h3>Motion detection status</h3>
        <ul>
            <li>Last send timestamp: {last_send_time} {minutes_since_last_send}m ago</li>
            <li>Current hour out of range: {status.current_hour_out_of_range}</li>
        </ul>
    """, None)

def process_config_command(mail_options : MailOptions, motion_options : MotionOptions):
    "Send the current configuration in an email"
    send_text(mail_options, f"""
        <h3>Motion detection configuration</h3>
        <ul>
            <li>command_polling_minutes: {motion_options.command_polling_minutes}</li>
            <li>has_display: {motion_options.has_display}</li>
            <li>image_delay_seconds: {motion_options.image_delay_seconds}</li>
            <li>image_save_dir: {motion_options.image_save_dir}</li>
            <li>max_hour: {motion_options.max_hour}</li>
            <li>min_area: {motion_options.min_area}</li>
            <li>min_hour: {motion_options.min_hour}</li>
            <li>threshold: {motion_options.threshold}</li>
            <li>time_limit_minutes: {motion_options.time_limit_minutes}</li>
        </ul>

        <h3>Email configuration</h3>
        <ul>
            <li>command_keyword: {mail_options.command_keyword}</li>
            <li>delete_commands: {mail_options.delete_commands}</li>
            <li>from_email: {mail_options.from_email}</li>
            <li>log_file_line_limit: {mail_options.log_file_line_limit}</li>
            <li>log_file_name: {mail_options.log_file_name}</li>
            <li>message: {mail_options.message}</li>
            <li>smtp_port: {mail_options.smtp_port}</li>
            <li>smtp_server: {mail_options.smtp_server}</li>
            <li>subject: {mail_options.subject}</li>
            <li>to_email: {mail_options.to_email}</li>
            <li>username: {mail_options.username}</li>
        </ul>
    """, None)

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
                if mail_options.delete_commands:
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
    process_logs_command(mail)

    m = MotionStatus()
    m.last_send_timestamp = time.localtime(time.time() - 3600)  # 1 hour ago
    m.current_hour_out_of_range = True
    process_status_command(mail, m)
