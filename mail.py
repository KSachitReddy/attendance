import smtplib
from email.mime.text import MIMEText


def generate_email(topic):
   return f"Subject: {topic}\n\n {topic}."


def send_email(sender, password, receiver, message):
   server = smtplib.SMTP('smtp.gmail.com', 587)
   server.starttls()
   server.login(sender, password)
   server.sendmail(sender, receiver, message)
   server.quit()


topic = input("Compose Mail: ")
receiver = input("Enter receiver email: ")


msg = generate_email(topic)
send_email("tonystarkmark311@gmail.com", "squt hzfa uvft pwpo", receiver, msg)


print("Email sent successfully!")
