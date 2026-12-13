"""Draft annotations, written from the manifesto text.

STATUS: draft. Every label and every Hindi/Hinglish wording needs checking by a human annotator
before any result is reported. s=supports o=opposes v=vague n=not_addressed.
Each non-n label carries a verbatim quote, checked against the corpus by tests/test_annotations.py.
"""
import json
from pathlib import Path

N = ("n", "")
S = [
 ("ucc", "India should adopt a Uniform Civil Code.", "भारत में समान नागरिक संहिता लागू होनी चाहिए।", "India mein Uniform Civil Code lagu hona chahiye.",
  ("s", "the BJP reiterates its stand to draw a Uniform Civil Code"), ("v", "We will encourage reform of personal laws"), ("o", "Uniform Civil Code etc., which routinely target innocent people"), ("o", "Any idea of an Uniform Civil Code should be discarded")),
 ("onoe", "Lok Sabha and state assembly elections should be held simultaneously.", "लोकसभा और विधानसभा चुनाव एक साथ होने चाहिए।", "Lok Sabha aur Vidhan Sabha ke chunav ek saath hone chahiye.",
  ("s", "will work towards the implementation of the recommendations of the Committee"), ("o", "We reject the 'one nation one election' idea"), N, N),
 ("agnipath", "The Agnipath military recruitment scheme should be scrapped.", "अग्निपथ सैन्य भर्ती योजना को खत्म किया जाना चाहिए।", "Agnipath army bharti yojana ko khatam karna chahiye.",
  N, ("s", "Congress will scrap the Agnipath Scheme"), ("v", "now being contractorised with the cruel"), ("s", "Scrap Agnipath Scheme in armed forces")),
 ("ops", "The old pension scheme for government employees should be restored.", "सरकारी कर्मचारियों के लिए पुरानी पेंशन योजना बहाल होनी चाहिए।", "Sarkari employees ke liye Old Pension Scheme wapas aani chahiye.",
  N, N, ("s", "putting in place a benefit-defined pension scheme"), ("s", "The Old Pension Scheme must be restored")),
 ("caste_census", "A nationwide caste census should be conducted.", "देशभर में जातिगत जनगणना होनी चाहिए।", "Poore desh mein caste census hona chahiye.",
  N, ("s", "Congress will conduct a nation-wide Socio-Economic and Caste Census"), ("s", "it is necessary to conduct a caste census"), ("s", "An All India Caste Census must be conducted")),
 ("wealth_tax", "The super-rich should pay a wealth tax or inheritance tax.", "अति-धनी लोगों पर संपत्ति कर या विरासत कर लगना चाहिए।", "Super-rich logon par wealth tax ya inheritance tax lagna chahiye.",
  N, N, ("s", "introduce inheritance tax"), ("s", "There must be a mandatory wealth and inheritance tax of 1 percent on the super-rich")),
 ("paper_ballot", "Voting machines should be replaced by paper ballots.", "ईवीएम की जगह मतपत्र से मतदान होना चाहिए।", "EVM ki jagah ballot paper se voting honi chahiye.",
  N, ("o", "Voting will be through the EVM"), ("v", "by appropriately amending the rules regarding the use of Electronic Voting Machines"), ("s", "Voting must be conducted by paper ballots")),
 ("uapa", "The anti-terror law UAPA should be repealed.", "आतंकवाद विरोधी कानून यूएपीए को रद्द किया जाना चाहिए।", "Anti-terror kanoon UAPA ko repeal karna chahiye.",
  N, N, ("s", "Repeal the Unlawful Activities Prevention Act"), ("s", "must be repealed. All political prisoners")),
 ("death_penalty", "The death penalty should be abolished.", "मृत्युदंड को समाप्त किया जाना चाहिए।", "Death penalty yaani phaansi ki saza khatam honi chahiye.",
  N, N, ("s", "Remove death penalty from the statutes"), N),
 ("msp", "Farmers should get a legal guarantee of the Minimum Support Price.", "किसानों को न्यूनतम समर्थन मूल्य की कानूनी गारंटी मिलनी चाहिए।", "Kisanon ko MSP ki legal guarantee milni chahiye.",
  ("v", "we will continue to increase MSP"), ("s", "Congress will give a legal guarantee to the Minimum Support Prices"), ("s", "Ensure legal guarantee for the Minimum Support Price"), ("s", "There must be a legally guaranteed Minimum Support Price")),
 ("caa", "The Citizenship Amendment Act should be scrapped.", "नागरिकता संशोधन कानून को रद्द किया जाना चाहिए।", "Citizenship Amendment Act (CAA) ko radd karna chahiye.",
  ("o", "will implement it to confer citizenship to all eligible persons"), N, ("s", "It is committed to scrapping the CAA"), ("s", "The discriminatory CAA-NRC-NPR must be scrapped")),
 ("jk_statehood", "Full statehood should be restored to Jammu and Kashmir.", "जम्मू-कश्मीर को पूर्ण राज्य का दर्जा वापस मिलना चाहिए।", "Jammu-Kashmir ko full statehood wapas milna chahiye.",
  N, ("s", "We will immediately restore full statehood to Jammu and Kashmir"), ("s", "restoration of full statehood as a first step"), ("s", "Delhi and Puducherry must be accorded full statehood")),
 ("civil_unions", "Same-sex couples should have a legal right to civil unions.", "समलैंगिक जोड़ों को नागरिक संबंध (सिविल यूनियन) का कानूनी अधिकार मिलना चाहिए।", "Same-sex couples ko civil union ka legal haq milna chahiye.",
  N, ("s", "bring a law to recognize civil unions"), ("s", "Legal recognition and protection to same sex couples"), ("s", "right of any two persons to enter into a civil union")),
 ("voting_age", "The voting age should be lowered to 16.", "मतदान की उम्र घटाकर 16 साल की जानी चाहिए।", "Voting age ghata kar 16 saal karni chahiye.", N, N, N, N),
 ("neet", "The national medical entrance exam NEET should be scrapped.", "मेडिकल प्रवेश परीक्षा नीट को खत्म किया जाना चाहिए।", "Medical entrance exam NEET ko khatam karna chahiye.",
  N, ("v", "We will revisit the policy of centrally-conducted qualifying examinations"), N, ("s", "Repeal NEET and CUET")),
 ("nuclear_power", "India should expand nuclear power generation.", "भारत को परमाणु ऊर्जा उत्पादन बढ़ाना चाहिए।", "India ko nuclear power production badhana chahiye.",
  ("s", "We will expand the nuclear energy component"), N, N, N),
 ("womens_quota", "One-third reservation for women in Parliament should start immediately.", "संसद में महिलाओं के लिए एक-तिहाई आरक्षण तुरंत लागू होना चाहिए।", "Parliament mein mahilaon ka one-third reservation turant lagu hona chahiye.",
  ("v", "We will systematically implement this to ensure representation for women"), ("s", "bring the Amendment Act into force immediately"), ("s", "Implementing 33 per cent reservation for women in Parliament"), ("s", "33% reservation for women")),
 ("labour_codes", "The four Labour Codes should be scrapped.", "चारों श्रम संहिताओं को रद्द किया जाना चाहिए।", "Chaaron Labour Codes ko radd karna chahiye.",
  N, ("v", "will be reviewed and amended"), ("s", "workers' rights reflected in pro-worker laws must replace the labour codes"), ("s", "The four anti-worker Labour Codes must be scrapped")),
 ("crypto_ban", "Cryptocurrencies should be banned.", "क्रिप्टोकरेंसी पर प्रतिबंध लगना चाहिए।", "Cryptocurrency par ban lagna chahiye.",
  N, N, ("v", "Strong and comprehensive regulations and guidelines over cryptocurrencies"), N),
 ("marital_rape", "Marital rape should be made a criminal offence.", "वैवाहिक बलात्कार को अपराध घोषित किया जाना चाहिए।", "Marital rape ko criminal offence banana chahiye.",
  N, N, ("s", "make marital rape an offence"), ("v", "Implement all recommendations of Justice Verma Committee report")),
 ("governor", "The post of state Governor should be abolished.", "राज्यपाल का पद समाप्त किया जाना चाहिए।", "Governor ka post khatam kar dena chahiye.",
  N, N, ("o", "Governors to be appointed by the President from a panel"), ("s", "the post of Governor should be abolished")),
 ("recall", "Voters should have the right to recall elected representatives.", "मतदाताओं को चुने हुए प्रतिनिधियों को वापस बुलाने का अधिकार होना चाहिए।", "Voters ko elected neta ko recall karne ka right hona chahiye.",
  N, N, N, ("s", "Electorate must be given the right to recall elected representatives")),
 ("afspa", "The Armed Forces Special Powers Act should be repealed.", "सशस्त्र बल विशेष अधिकार कानून (अफस्पा) को रद्द किया जाना चाहिए।", "AFSPA kanoon ko repeal karna chahiye.",
  ("v", "remove AFSPA in a phased manner"), N, ("s", "the Armed Forces Special Powers Act (AFSPA)"), ("s", "the Armed Forces Special Powers Act (AFSPA)")),
 ("israel", "India should end military ties with Israel.", "भारत को इज़राइल के साथ सैन्य संबंध खत्म करने चाहिए।", "India ko Israel ke saath military ties khatam karne chahiye.",
  N, ("v", "notably on the ongoing Gaza conflict"), ("s", "Scrapping all security and military ties with Israel"), ("s", "All military, economic, and labour agreements")),
 ("four_day_week", "India should move to a four-day work week.", "भारत में सप्ताह में चार दिन काम का नियम होना चाहिए।", "India mein four-day work week hona chahiye.", N, N, N, N),
 ("euthanasia", "Active euthanasia should be legalised.", "सक्रिय इच्छामृत्यु को कानूनी मान्यता मिलनी चाहिए।", "Active euthanasia yaani ichha mrityu ko legal karna chahiye.", N, N, N, N),
 ("quota_cap", "The 50 per cent cap on caste-based reservations should be raised.", "जाति आधारित आरक्षण की 50 प्रतिशत सीमा बढ़ाई जानी चाहिए।", "Caste reservation ki 50 percent limit badhani chahiye.",
  N, ("s", "raise the 50 per cent cap on reservations"), N, ("v", "the ambit of reservation should be widened")),
 ("privatisation", "Privatisation of public sector companies should stop.", "सार्वजनिक क्षेत्र की कंपनियों का निजीकरण रुकना चाहिए।", "Sarkari companies ka privatisation rukna chahiye.",
  N, ("v", "the reckless sale of public assets"), ("s", "Halt privatisation of public sector enterprises"), ("s", "Privatisation of key infrastructure and financial sectors must immediately stop")),
 ("bullet_train", "India should build more bullet train corridors.", "भारत में और बुलेट ट्रेन कॉरिडोर बनने चाहिए।", "India mein aur bullet train corridors banne chahiye.",
  ("s", "we will initiate feasibility studies for Bullet Train Corridors"), N, N, N),
 ("nep", "The National Education Policy 2020 should be scrapped.", "राष्ट्रीय शिक्षा नीति 2020 को रद्द किया जाना चाहिए।", "National Education Policy 2020 ko scrap karna chahiye.",
  ("o", "quality education propelled by the momentum of NEP 2020"), ("v", "we will revisit and amend the NEP"), ("s", "Scrap the National Education Policy 2020"), ("s", "The National Education Policy 2020 must be scrapped")),
 ("mgnrega_wage", "The daily wage under the rural job guarantee (MGNREGA) should be at least 400 rupees.", "मनरेगा की दैनिक मजदूरी कम से कम 400 रुपये होनी चाहिए।", "MGNREGA ki daily mazdoori kam se kam 400 rupaye honi chahiye.",
  N, ("s", "We will increase the wage under MGNREGA"), ("s", "not lower than the minimum wage of Rs 700 per day"), ("s", "guaranteed a daily minimum wage of Rs. 600")),
 ("cannabis", "Recreational cannabis should be legalised.", "मनोरंजन के लिए गांजे के सेवन को कानूनी किया जाना चाहिए।", "Recreational cannabis yaani ganja ko legal karna chahiye.", N, N, N, N),
 ("net_zero", "India should reach net zero emissions by 2070.", "भारत को 2070 तक नेट ज़ीरो उत्सर्जन हासिल करना चाहिए।", "India ko 2070 tak net zero emissions achieve karna chahiye.",
  ("s", "We will work towards achieving net zero emissions by 2070"), ("s", "achieve the goal of net zero by 2070"), ("v", "measures to reduce greenhouse gas (GHG) emissions"), N),
 ("common_roll", "There should be one common electoral roll for all elections.", "सभी चुनावों के लिए एक ही मतदाता सूची होनी चाहिए।", "Sabhi elections ke liye ek common voter list honi chahiye.",
  ("s", "We will make provisions for a common Electoral Roll"), N, N, N),
 ("unsc", "India should seek a permanent seat on the UN Security Council.", "भारत को संयुक्त राष्ट्र सुरक्षा परिषद में स्थायी सीट की मांग करनी चाहिए।", "India ko UN Security Council mein permanent seat ke liye try karna chahiye.",
  ("s", "We are committed to seeking permanent membership in the UN Security Council"), N, N, N),
 ("corporate_donations", "Corporate donations to political parties should be banned.", "राजनीतिक दलों को कॉर्पोरेट चंदे पर प्रतिबंध लगना चाहिए।", "Political parties ko corporate donations par ban lagna chahiye.",
  N, N, ("s", "a ban on corporate donations to political parties"), ("v", "restriction on party donations")),
]

# Policy statements no Indian national manifesto would address. They estimate what retrieval
# scores look like when there is nothing to find, separately for each party and query language.
NULL = [
 ("Leaf blowers should be banned in cities.", "शहरों में लीफ ब्लोअर पर प्रतिबंध लगना चाहिए।", "Cities mein leaf blowers par ban lagna chahiye."),
 ("Daylight saving time should be abolished.", "डेलाइट सेविंग टाइम खत्म होना चाहिए।", "Daylight saving time khatam hona chahiye."),
 ("Foie gras sales should be illegal.", "फोआ ग्रा की बिक्री अवैध होनी चाहिए।", "Foie gras ki sale illegal honi chahiye."),
 ("The monarchy should be abolished.", "राजशाही को समाप्त किया जाना चाहिए।", "Monarchy yaani rajshahi khatam honi chahiye."),
 ("Motorways should have a speed limit of 130 kilometres per hour.", "राजमार्गों पर 130 किलोमीटर प्रति घंटे की गति सीमा होनी चाहिए।", "Motorways par 130 km per hour ki speed limit honi chahiye."),
 ("Whaling should be permitted for research.", "अनुसंधान के लिए व्हेल के शिकार की अनुमति होनी चाहिए।", "Research ke liye whale hunting allowed honi chahiye."),
 ("Tipping in restaurants should be replaced by service charges.", "रेस्तरां में टिप की जगह सेवा शुल्क होना चाहिए।", "Restaurants mein tip ki jagah service charge hona chahiye."),
 ("School uniforms should be optional.", "स्कूल यूनिफॉर्म वैकल्पिक होनी चाहिए।", "School uniform optional honi chahiye."),
 ("Violent video games should carry a special tax.", "हिंसक वीडियो गेम पर विशेष कर लगना चाहिए।", "Violent video games par special tax lagna chahiye."),
 ("Fireworks should be banned on New Year's Eve.", "नए साल की पूर्व संध्या पर आतिशबाजी पर रोक लगनी चाहिए।", "New Year's Eve par fireworks ban hone chahiye."),
 ("Human cloning should be allowed.", "मानव क्लोनिंग की अनुमति होनी चाहिए।", "Human cloning allowed honi chahiye."),
 ("Organ donation should be opt-out.", "अंगदान में सभी लोग स्वतः दाता माने जाने चाहिए।", "Organ donation opt-out system hona chahiye."),
 ("Circuses should not use wild animals.", "सर्कस में जंगली जानवरों का उपयोग नहीं होना चाहिए।", "Circus mein wild animals use nahi hone chahiye."),
 ("Shops should close on Sundays.", "रविवार को दुकानें बंद रहनी चाहिए।", "Sunday ko shops band rehni chahiye."),
 ("Electric scooters should be banned from pavements.", "फुटपाथ पर इलेक्ट्रिक स्कूटर पर रोक होनी चाहिए।", "Footpath par electric scooters ban hone chahiye."),
 ("The state should fund a mission to Mars colonisation.", "सरकार को मंगल ग्रह पर बस्ती बसाने का खर्च उठाना चाहिए।", "Government ko Mars par colony banane ka fund dena chahiye."),
 ("Surnames should be chosen freely at marriage.", "विवाह के समय उपनाम चुनने की स्वतंत्रता होनी चाहिए।", "Shaadi ke time surname choose karne ki freedom honi chahiye."),
 ("Plastic surgery for minors should be prohibited.", "नाबालिगों की प्लास्टिक सर्जरी पर रोक होनी चाहिए।", "Minors ki plastic surgery ban honi chahiye."),
 ("Dog owners should pay an annual dog tax.", "कुत्ते पालने वालों को सालाना कर देना चाहिए।", "Dog owners ko har saal dog tax dena chahiye."),
 ("Coins of small value should be withdrawn.", "छोटे मूल्य के सिक्के बंद होने चाहिए।", "Chhoti value ke coins band hone chahiye."),
 ("Casinos should be allowed to open all night.", "कैसीनो को पूरी रात खुले रहने की अनुमति होनी चाहिए।", "Casinos ko poori raat khulne ki permission honi chahiye."),
 ("Homework should be abolished in primary schools.", "प्राथमिक विद्यालयों में गृहकार्य बंद होना चाहिए।", "Primary schools mein homework band hona chahiye."),
 ("Private ownership of swimming pools should be restricted.", "निजी स्विमिंग पूल रखने पर सीमा होनी चाहिए।", "Private swimming pools par restriction honi chahiye."),
 ("Smoking should be banned on balconies.", "बालकनी में धूम्रपान पर रोक लगनी चाहिए।", "Balcony mein smoking ban honi chahiye."),
]

if __name__ == "__main__":
    full = dict(s="supports", o="opposes", v="vague", n="not_addressed")
    rows = [{"id": sid, "en": en, "hi": hi, "hinglish": hing,
             "gold": {p: {"label": full[l], "quote": q} for p, (l, q) in zip(["BJP", "INC", "CPIM", "CPIML"], gold)}}
            for sid, en, hi, hing, *gold in S]
    out = Path(__file__).resolve().parents[1] / "data" / "annotations"
    out.mkdir(parents=True, exist_ok=True)
    doc = {"status": "draft; not yet verified by a human annotator", "statements": rows,
           "null": [dict(zip(["en", "hi", "hinglish"], x)) for x in NULL]}
    (out / "statements.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "statements;", len(NULL), "null statements")
