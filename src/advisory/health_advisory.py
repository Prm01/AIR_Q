from src.config import AQI_BREAKPOINTS, CITIES

REGIONAL_LANGUAGES = {
    "Hindi": "hi",
    "Marathi": "mr",
    "Bengali": "bn",
    "Kannada": "kn",
    "Tamil": "ta",
    "Telugu": "te",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Malayalam": "ml",
    "Odia": "or",
    "Assamese": "as",
}

HEALTH_MESSAGES = {
    "Good": {
        "en": "Air quality is satisfactory. Safe for outdoor activities.",
        "hi": "वायु गुणवत्ता संतोषजनक है। बाहरी गतिविधियों के लिए सुरक्षित।",
        "bn": "বায়ুর গুণমান সন্তোষজনক। বাইরের কার্যকলাপের জন্য নিরাপদ।",
        "ta": "காற்றின் தரம் திருப்திகரமாக உள்ளது. வெளிப்புற நடவடிக்கைகளுக்கு பாதுகாப்பானது.",
        "te": "గాలి నాణ్యత సంతృప్తికరంగా ఉంది. బహిరంగ కార్యకలాపాలకు సురక్షితం.",
        "kn": "ವಾಯು ಗುಣಮಟ್ಟ ತೃಪ್ತಿಕರವಾಗಿದೆ. ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಗಳಿಗೆ ಸುರಕ್ಷಿತ.",
        "mr": "हवेची गुणवत्ता समाधानकारक आहे. बाहेरील क्रियाकलापांसाठी सुरक्षित.",
        "gu": "હવાની ગુણવત્તા સંતોષકારક છે. બહારની પ્રવૃત્તિઓ માટે સુરક્ષિત.",
    },
    "Satisfactory": {
        "en": "Air quality is acceptable. Minor discomfort for sensitive individuals.",
        "hi": "वायु गुणवत्ता स्वीकार्य है। संवेदनशील व्यक्तियों के लिए मामूली असुविधा।",
        "bn": "বায়ুর গুণমান গ্রহণযোগ্য। সংবেদনশীল ব্যক্তিদের জন্য সামান্য অস্বস্তি।",
        "ta": "காற்றின் தரம் ஏற்றுக்கொள்ளத்தக்கது. உணர்திறன் உள்ளவர்களுக்கு சிறிதளவு அசௌகரியம்.",
        "te": "గాలి నాణ్యత ఆమోదయోగ్యంగా ఉంది. సున్నితమైన వ్యక్తులకు కొంచెం అసౌకర్యం.",
        "kn": "ವಾಯು ಗುಣಮಟ್ಟ ಸ್ವೀಕಾರಾರ್ಹವಾಗಿದೆ. ಸೂಕ್ಷ್ಮ ವ್ಯಕ್ತಿಗಳಿಗೆ ಸಣ್ಣ ಅನಾನುಕೂಲ.",
        "mr": "हवेची गुणवत्ता स्वीकार्य आहे. संवेदनशील व्यक्तींना किरकोळ अस्वस्थता.",
        "gu": "હવાની ગુણવત્તા સ્વીકાર્ય છે. સંવેદનશીલ વ્યક્તિઓ માટે થોડી અગવડતા.",
    },
    "Moderate": {
        "en": "Air quality is moderate. Reduce prolonged outdoor exertion.",
        "hi": "वायु गुणवत्ता मध्यम है। लंबे समय तक बाहरी परिश्रम कम करें।",
        "bn": "বায়ুর গুণমান মাঝারি। দীর্ঘক্ষণ বাইরে পরিশ্রম কমান।",
        "ta": "காற்றின் தரம் மிதமானது. நீண்ட நேரம் வெளிப்புற உழைப்பைக் குறைக்கவும்.",
        "te": "గాలి నాణ్యత మితంగా ఉంది. ఎక్కువసేపు బహిరంగ శ్రమను తగ్గించండి.",
        "kn": "ವಾಯು ಗುಣಮಟ್ಟ ಮಧ್ಯಮವಾಗಿದೆ. ದೀರ್ಘಕಾಲದ ಹೊರಾಂಗಣ ಶ್ರಮವನ್ನು ಕಡಿಮೆ ಮಾಡಿ.",
        "mr": "हवेची गुणवत्ता मध्यम आहे. दीर्घकाळ बाहेरील श्रम कमी करा.",
        "gu": "હવાની ગુણવત્તા મધ્યમ છે. લાંબા સમય સુધી બહારની મહેનત ઘટાડો.",
    },
    "Poor": {
        "en": "Poor air quality. Avoid outdoor activities. Wear mask if stepping out.",
        "hi": "खराब वायु गुणवत्ता। बाहरी गतिविधियों से बचें। बाहर निकलने पर मास्क पहनें।",
        "bn": "দুর্বল বায়ুর গুণমান। বাইরের কার্যকলাপ এড়িয়ে চলুন। বাইরে গেলে মাস্ক পরুন।",
        "ta": "மோசமான காற்றின் தரம். வெளிப்புற நடவடிக்கைகளைத் தவிர்க்கவும். வெளியே சென்றால் மாஸ்க் அணியவும்.",
        "te": "పేలవమైన గాలి నాణ్యత. బహిరంగ కార్యకలాపాలను నివారించండి. బయటికి వెళితే మాస్క్ ధరించండి.",
        "kn": "ಕಳಪೆ ವಾಯು ಗುಣಮಟ್ಟ. ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಗಳನ್ನು ತಪ್ಪಿಸಿ. ಹೊರಗೆ ಹೋದರೆ ಮಾಸ್ಕ್ ಧರಿಸಿ.",
        "mr": "खराब हवेची गुणवत्ता. बाहेरील क्रियाकलाप टाळा. बाहेर पडताना मास्क घाला.",
        "gu": "નબળી હવાની ગુણવત્તા. બહારની પ્રવૃત્તિઓ ટાળો. બહાર નીકળતા માસ્ક પહેરો.",
    },
    "Very Poor": {
        "en": "Very poor air quality. Health emergency for all. Stay indoors, use air purifier.",
        "hi": "बहुत खराब वायु गुणवत्ता। सभी के लिए स्वास्थ्य आपातकाल। घर के अंदर रहें, एयर प्यूरीफायर का उपयोग करें।",
        "bn": "খুব দুর্বল বায়ুর গুণমান। সবার জন্য স্বাস্থ্য জরুরি অবস্থা। বাড়ির ভিতরে থাকুন, এয়ার পিউরিফায়ার ব্যবহার করুন।",
        "ta": "மிக மோசமான காற்றின் தரம். அனைவருக்கும் சுகாதார அவசரநிலை. உள்ளே இருங்கள், ஏர் பியூரிஃபையர் பயன்படுத்தவும்.",
        "te": "చాలా పేలవమైన గాలి నాణ్యత. అందరికీ ఆరోగ్య అత్యవసరం. ఇంటి లోపల ఉండండి, ఎయిర్ ప్యూరిఫైయర్ ఉపయోగించండి.",
        "kn": "ಅತ್ಯಂತ ಕಳಪೆ ವಾಯು ಗುಣಮಟ್ಟ. ಎಲ್ಲರಿಗೂ ಆರೋಗ್ಯ ತುರ್ತುಸ್ಥಿತಿ. ಒಳಾಂಗಣದಲ್ಲಿ ಇರಿ, ಏರ್ ಪ್ಯೂರಿಫೈಯರ್ ಬಳಸಿ.",
        "mr": "अत्यंत खराब हवेची गुणवत्ता. सर्वांसाठी आरोग्य आणीबाणी. घरात रहा, एर प्युरिफायर वापरा.",
        "gu": "ખૂબ જ નબળી હવાની ગુણવત્તા. બધા માટે આરોગ્ય કટોકટી. ઘરની અંદર રહો, એર પ્યુરિફાયરનો ઉપયોગ કરો.",
    },
    "Severe": {
        "en": "Severe air quality! Health emergency. Close doors and windows. Seek medical help if symptoms appear.",
        "hi": "गंभीर वायु गुणवत्ता! स्वास्थ्य आपातकाल। दरवाजे और खिड़कियां बंद करें। लक्षण दिखने पर चिकित्सा सहायता लें।",
        "bn": "মারাত্মক বায়ুর গুণমান! স্বাস্থ্য জরুরি অবস্থা। দরজা-জানালা বন্ধ করুন। লক্ষণ দেখা দিলে চিকিৎসা সহায়তা নিন।",
        "ta": "கடுமையான காற்றின் தரம்! சுகாதார அவசரநிலை. கதவுகள் மற்றும் ஜன்னல்களை மூடவும். அறிகுறிகள் தோன்றினால் மருத்துவ உதவியை நாடுங்கள்.",
        "te": "తీవ్రమైన గాలి నాణ్యత! ఆరోగ్య అత్యవసరం. తలుపులు మరియు కిటికీలు మూసివేయండి. లక్షణాలు కనిపిస్తే వైద్య సహాయం తీసుకోండి.",
        "kn": "ತೀವ್ರ ವಾಯು ಗುಣಮಟ್ಟ! ಆರೋಗ್ಯ ತುರ್ತುಸ್ಥಿತಿ. ಬಾಗಿಲು ಮತ್ತು ಕಿಟಕಿಗಳನ್ನು ಮುಚ್ಚಿ. ರೋಗಲಕ್ಷಣಗಳು ಕಂಡುಬಂದರೆ ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ.",
        "mr": "गंभीर हवेची गुणवत्ता! आरोग्य आणीबाणी. दरवाजे आणि खिडक्या बंद करा. लक्षणे दिसल्यास वैद्यकीय मदत घ्या.",
        "gu": "ગંભીર હવાની ગુણવત્તા! આરોગ્ય કટોકટી. દરવાજા અને બારીઓ બંધ કરો. લક્ષણો દેખાય તો તબીબી સહાય લો.",
    },
}


VULNERABLE_GROUPS_ADVISORIES = {
    "children": {
        "en": "Keep children indoors. Avoid outdoor play and sports activities.",
        "hi": "बच्चों को घर के अंदर रखें। बाहरी खेल और खेल गतिविधियों से बचें।",
    },
    "elderly": {
        "en": "Elderly citizens should remain indoors. Keep medications handy.",
        "hi": "बुजुर्ग नागरिकों को घर के अंदर रहना चाहिए। दवाएं पास में रखें।",
    },
    "pregnant": {
        "en": "Pregnant women should avoid outdoor exposure. Use N95 mask if necessary.",
        "hi": "गर्भवती महिलाओं को बाहरी जोखिम से बचना चाहिए। आवश्यक होने पर N95 मास्क का उपयोग करें।",
    },
    "respiratory": {
        "en": "Asthma/COPD patients: carry inhaler, avoid outdoors, consult doctor if symptoms worsen.",
        "hi": "अस्थमा/सीओपीडी रोगी: इनहेलर साथ रखें, बाहर जाने से बचें, लक्षण बिगड़ने पर डॉक्टर से परामर्श करें।",
    },
    "heart": {
        "en": "Heart patients: avoid exertion, monitor symptoms, seek immediate help if chest discomfort.",
        "hi": "हृदय रोगी: परिश्रम से बचें, लक्षणों की निगरानी करें, सीने में तकलीफ होने पर तुरंत सहायता लें।",
    },
}


def get_aqi_category(aqi):
    for low, high, label, color in AQI_BREAKPOINTS:
        if low <= aqi <= high:
            return label, color
    return "Severe", "#7e0023"


def get_health_advisory(aqi, city_name, language="en"):
    category, color = get_aqi_category(aqi)
    lang_code = REGIONAL_LANGUAGES.get(language, "en")

    message = HEALTH_MESSAGES.get(category, HEALTH_MESSAGES["Moderate"])
    advisory = message.get(lang_code, message.get("en", ""))

    city_lang = CITIES.get(city_name, {}).get("lang", "Hindi")
    city_lang_code = REGIONAL_LANGUAGES.get(city_lang, "en")
    city_advisory = message.get(city_lang_code, message.get("en", ""))

    return {
        "aqi": aqi,
        "category": category,
        "color": color,
        "advisory_en": message.get("en", ""),
        "advisory_local": city_advisory,
        "advisory_preferred": advisory,
        "language": language,
        "city_language": city_lang,
    }


def get_vulnerable_advisory(aqi):
    category, _ = get_aqi_category(aqi)
    risk_level = {"Good": "none", "Satisfactory": "low", "Moderate": "moderate",
                   "Poor": "high", "Very Poor": "very_high", "Severe": "critical"}
    risk = risk_level.get(category, "moderate")

    advisories = {}
    if risk in ("high", "very_high", "critical"):
        for group, msgs in VULNERABLE_GROUPS_ADVISORIES.items():
            advisories[group] = msgs["en"]

    return {"risk_level": risk, "advisories": advisories}
