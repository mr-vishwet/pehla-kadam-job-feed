"""Hand-written draft replies (10) for the Beep Gen AI task.

Each draft was written by hand against reply_policy.txt — no LLM was used
for the drafts. Every draft is under 60 words, polite, no emojis, Hinglish
if the customer wrote Hinglish, and follows the policy rule for its intent:
  payment_failed  -> auto-reversal 5-7 working days, ask for UPI ID,
                     never promise an instant refund
  refund_request  -> full refund within 7 days if under 30% watched,
                     otherwise no refund, offer a course switch
  certificate     -> issued within 24h of passing the final test;
                     name corrections take 48h
  job_guarantee   -> never promise a job / placement / internship
  price_question  -> Rs 249 per course, Data Analytics Pro Rs 1,499,
                     no discount codes, no EMI
  stop_messages   -> one line confirming unsubscribed, nothing else

Word counts were verified by script (see README). Keys are message_ids.
"""

DRAFTS = {
    # M018 payment_failed — "payment failed but money debited from my account"
    "M018": (
        "Sorry about this. If the money was debited, it auto-reverses within "
        "5-7 working days. Please share your UPI transaction ID here so we "
        "can check it for you."
    ),
    # M012 refund_request — "Bhai refund process kya hai? 3 din pehle liya tha ?"
    "M012": (
        "Refund 7 din ke andar milta hai, agar course 30% se kam dekha hai to "
        "full refund milega. Aapne 3 din pehle liya tha, to please apna order "
        "ID bhej dein, hum check karke batate hain."
    ),
    # M005 certificate_not_received — "Test pass kiya, certificate kab milega?"
    "M005": (
        "Certificate final test pass karne ke 24 ghante ke andar mil jata hai. "
        "Aapka test pass ho gaya hai, to aaj hi aapko download link mil "
        "jayega. Naam me correction ho to 48 ghante lagte hain."
    ),
    # M006 login_issue — "hello sir, otp nahi aa raha login ke liye asap"
    "M006": (
        "OTP na aane par pehle apna mobile number aur network check karein, "
        "phir dobara try karein. Agar phir bhi OTP na aaye to apna registered "
        "number bhej dein, hum aapka login theek kar denge."
    ),
    # M042 course_access — "Hi, videos are not loading !!"
    "M042": (
        "Sorry the videos are not loading. Please try closing the app and "
        "opening it again on a stable connection. If it still does not load, "
        "tell us which lesson and we will fix it for you."
    ),
    # M001 price_question — "Pls reply price kya hai spoken english ka"
    "M001": (
        "Spoken English course ki price Rs 249 hai. Abhi koi discount code "
        "nahi hai aur EMI available nahi hai. Aap app se turant enrol kar "
        "sakte hain."
    ),
    # M020 price_question (extra) — "Urgent!! is there any discount code"
    "M020": (
        "There are no discount codes right now. Each course is Rs 249, and "
        "Data Analytics Pro is Rs 1,499. EMI is not available at the moment."
    ),
    # M002 job_guarantee_question — "do you give placement guarantee"
    "M002": (
        "We do not promise a job, placement or internship. The course teaches "
        "you skills, gives practice, and a certificate on passing the final "
        "test, which you can show to employers."
    ),
    # M009 stop_messages — "Bhai please stop sending messages thanks"
    "M009": "You have been unsubscribed.",
    # M028 stop_messages (extra) — "hello sir, stop"
    "M028": "You have been unsubscribed.",
}
