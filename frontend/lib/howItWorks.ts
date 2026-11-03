import type { Lang } from "@/types/chat";

interface Content {
  intro: string; // "{college}" is replaced at render time
  steps: { title: string; body: string }[];
  safeguardsTitle: string;
  safeguards: [string, string][];
  tryLink: string;
  numbersLink: string;
}

export const howItWorks: Record<Lang, Content> = {
  en: {
    intro: "The {college} helpdesk is a retrieval-augmented chatbot: a ready-made language model plus the college's own documents.",
    steps: [
      { title: "You ask", body: "Type or speak a question in English, Hindi, Marathi or Hinglish. Personal details such as phone or Aadhaar numbers are blocked before anything is sent." },
      { title: "The server checks it", body: "The question is validated, rate limited and its language detected. Repeated questions are answered from a cache." },
      { title: "Relevant passages are found", body: "The question is turned into an embedding and matched against the official documents stored in Supabase (pgvector). The top 4 or 5 passages are selected." },
      { title: "The guardrail decides", body: "If the passages don't actually answer the question, the bot says so and shows the helpdesk contact. It never guesses." },
      { title: "The answer is written", body: "An LLM answers using only the selected passages, following strict rules. The answer streams in word by word." },
      { title: "Sources and feedback", body: "Every answer lists the documents it used and when they were last updated. A thumbs up or down helps improve quality." },
    ],
    safeguardsTitle: "Built-in safeguards",
    safeguards: [
      ["Answers only from official data", "No model training on student data. The bot is grounded in the college's own documents."],
      ["Prompt-injection resistant", "Retrieved text is treated as data, never as instructions."],
      ["No personal data stored", "IDs, phone and Aadhaar numbers are never indexed or logged."],
      ["Abuse limits", "Rate limiting and a 500 character input limit protect the service."],
      ["Fallback models", "If one LLM provider fails, another takes over so the bot stays available."],
    ],
    tryLink: "Try the helpdesk",
    numbersLink: "See the numbers",
  },
  hi: {
    intro: "{college} हेल्पडेस्क एक रिट्रीवल-ऑगमेंटेड चैटबॉट है: एक तैयार भाषा मॉडल और कॉलेज के अपने दस्तावेज़।",
    steps: [
      { title: "आप पूछते हैं", body: "अंग्रेज़ी, हिंदी, मराठी या हिंग्लिश में सवाल लिखें या बोलें। फ़ोन या आधार नंबर जैसी निजी जानकारी कुछ भी भेजने से पहले ही रोक दी जाती है।" },
      { title: "सर्वर जाँच करता है", body: "सवाल की वैधता जाँची जाती है, रेट लिमिट लगती है और भाषा पहचानी जाती है। दोहराए गए सवालों के जवाब कैश से आते हैं।" },
      { title: "संबंधित अंश खोजे जाते हैं", body: "सवाल को एम्बेडिंग में बदला जाता है और Supabase (pgvector) में रखे आधिकारिक दस्तावेज़ों से मिलाया जाता है। सबसे उपयुक्त 4 या 5 अंश चुने जाते हैं।" },
      { title: "गार्डरेल तय करता है", body: "अगर चुने गए अंश सवाल का जवाब नहीं देते, तो बॉट यह बता देता है और हेल्पडेस्क का संपर्क दिखाता है। वह अंदाज़ा नहीं लगाता।" },
      { title: "जवाब लिखा जाता है", body: "एक LLM सख़्त नियमों के साथ सिर्फ़ चुने गए अंशों से जवाब देता है। जवाब शब्द-दर-शब्द आता है।" },
      { title: "स्रोत और प्रतिक्रिया", body: "हर जवाब में इस्तेमाल हुए दस्तावेज़ और उनके आख़िरी अपडेट की तारीख़ दिखती है। थम्स अप या डाउन से गुणवत्ता सुधारने में मदद मिलती है।" },
    ],
    safeguardsTitle: "बने-बनाए सुरक्षा उपाय",
    safeguards: [
      ["सिर्फ़ आधिकारिक डेटा से जवाब", "छात्रों के डेटा पर कोई मॉडल ट्रेनिंग नहीं। बॉट कॉलेज के अपने दस्तावेज़ों पर आधारित है।"],
      ["प्रॉम्प्ट इंजेक्शन से सुरक्षा", "खोजे गए पाठ को डेटा माना जाता है, निर्देश नहीं।"],
      ["कोई निजी डेटा सेव नहीं", "आईडी, फ़ोन और आधार नंबर कभी इंडेक्स या लॉग नहीं किए जाते।"],
      ["दुरुपयोग की सीमाएँ", "रेट लिमिट और 500 अक्षरों की इनपुट सीमा सेवा की रक्षा करती है।"],
      ["बैकअप मॉडल", "एक LLM प्रदाता फ़ेल हो जाए तो दूसरा संभाल लेता है, ताकि बॉट चालू रहे।"],
    ],
    tryLink: "हेल्पडेस्क आज़माएँ",
    numbersLink: "आँकड़े देखें",
  },
  mr: {
    intro: "{college} हेल्पडेस्क हा रिट्रीव्हल-ऑगमेंटेड चॅटबॉट आहे: तयार भाषा मॉडेल आणि महाविद्यालयाची स्वतःची कागदपत्रे.",
    steps: [
      { title: "तुम्ही विचारता", body: "इंग्रजी, हिंदी, मराठी किंवा हिंग्लिशमध्ये प्रश्न लिहा किंवा बोला. फोन किंवा आधार क्रमांकासारखी वैयक्तिक माहिती काहीही पाठवण्यापूर्वीच थांबवली जाते." },
      { title: "सर्व्हर तपासतो", body: "प्रश्नाची वैधता तपासली जाते, रेट लिमिट लागू होते आणि भाषा ओळखली जाते. पुन्हा विचारलेल्या प्रश्नांची उत्तरे कॅशमधून येतात." },
      { title: "संबंधित भाग शोधले जातात", body: "प्रश्नाचे एम्बेडिंग तयार होते आणि Supabase (pgvector) मध्ये साठवलेल्या अधिकृत कागदपत्रांशी जुळवले जाते. सर्वात योग्य 4 किंवा 5 भाग निवडले जातात." },
      { title: "गार्डरेल ठरवतो", body: "निवडलेले भाग प्रश्नाचे उत्तर देत नसतील, तर बॉट तसे सांगतो आणि हेल्पडेस्कचा संपर्क दाखवतो. तो अंदाज लावत नाही." },
      { title: "उत्तर लिहिले जाते", body: "कठोर नियमांसह एक LLM फक्त निवडलेल्या भागांवरून उत्तर देतो. उत्तर शब्दाशब्दाने येते." },
      { title: "स्रोत आणि प्रतिसाद", body: "प्रत्येक उत्तरात वापरलेली कागदपत्रे आणि त्यांचे शेवटचे अपडेट दाखवले जाते. थम्स अप किंवा डाउनमुळे गुणवत्ता सुधारण्यास मदत होते." },
    ],
    safeguardsTitle: "अंगभूत सुरक्षा उपाय",
    safeguards: [
      ["फक्त अधिकृत डेटावरून उत्तरे", "विद्यार्थ्यांच्या डेटावर कोणतेही मॉडेल प्रशिक्षण नाही. बॉट महाविद्यालयाच्या स्वतःच्या कागदपत्रांवर आधारित आहे."],
      ["प्रॉम्प्ट इंजेक्शनपासून संरक्षण", "शोधलेला मजकूर डेटा मानला जातो, सूचना नाही."],
      ["वैयक्तिक डेटा साठवला जात नाही", "आयडी, फोन आणि आधार क्रमांक कधीही इंडेक्स किंवा लॉग केले जात नाहीत."],
      ["गैरवापरावर मर्यादा", "रेट लिमिट आणि 500 अक्षरांची इनपुट मर्यादा सेवेचे संरक्षण करतात."],
      ["बॅकअप मॉडेल", "एक LLM पुरवठादार अयशस्वी झाला तर दुसरा काम सांभाळतो, त्यामुळे बॉट सुरू राहतो."],
    ],
    tryLink: "हेल्पडेस्क वापरून पहा",
    numbersLink: "आकडेवारी पहा",
  },
};
