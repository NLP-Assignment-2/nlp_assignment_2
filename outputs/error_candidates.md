# Error candidates (WIC test set and GPAC)

Test errors: 3219 of 21241 tokens (15.15%).

## 1. Ambiguous known word (seen with >= 2 tags in training)

Errors: 1510

Most common (gold -> predicted): VP->VREL (124), N->ADJ (118), VP->NP (68), NP->VP (67), VREL->VP (46)

- sent 4671: አቶ/ADJ ገብረመድህን/N ቸምረው/V እንደገለጹት/VP የግል/NP ባለሃብቶችም/N በግብርናና/NPC በተፈጥሮ/NP ሃብት/N ልማት/N ዘርፎች/N ላይ/PREP **[በሰፊው gold=ADJP pred=ADV]** እንዲሳተፉ/VP ለማድረግ/NP ግብርና/N ሚኒስቴር/N የሚቀጥልበት/VREL ሌላው/PRON ስራ/N ነው/AUX ።/PUNC  
  training tags of this word: {'ADJP': 2, 'ADV': 2, 'NP': 2}
- sent 2906: **[በመሆኑም gold=CONJ pred=NP]** ምርጫው/N አብዛኛውን/ADJ ህዝብ/N ያሳተፈ/VP እንዲሆን/VP ቦርዱ/N ተጨማሪ/ADJ የጊዜ/NP ገደብ/N እንዲሰጥ/VP ንቅናቄው/N ጠይቋል/V ።/PUNC  
  training tags of this word: {'NPC': 59, 'NP': 98, 'VP': 4, 'PRONP': 7, 'CONJ': 47, 'VPC': 3, 'VN': 4, 'ADV': 1}
- sent 4751: **[በተለይም gold=UNC pred=ADV]** አረሙ/VP በተስፋፋባቸው/VP የትግራይ/NP ፣/PUNC አማራ/N ፣/PUNC ኦሮሚያ/N ፣/PUNC ደቡብ/N ፣/PUNC ሀረሪና/NC ሶማሌ/N ክልሎች/N እንዲሁም/PRONP ድሬዳዋ/N መስተዳድር/N በመንገድ/NP ዳር/N ፣/PUNC በግጦሽና/NPC በከተማ/NP አካባቢዎች/N ሀብረተሰቡን/N በማስተባበር/NP በዘመቻ/N ለማጥፋት/NP ሰፊ/ADJ ትረት/N እየተደረገ/V መሆኑን/VN ዶክተሩ/N ተናግረዋል/V ።/PUNC  
  training tags of this word: {'ADV': 112, 'UNC': 18, 'ADJP': 2, 'N': 1, 'CONJ': 2, 'ADJ': 5, 'ADJC': 1, 'NPC': 2, 'VPC': 1, 'NC': 3, 'NP': 22}
- sent 4752: በተጨማሪ/NP በኦሮሚያ/NP ክልል/N የተለያዩ/VREL አካባቢዎች/N ሶስት/NUMCR ዙር/N የመከላከል/NP ዘመቻዎች/N መደረጋቸውን/VN የጠቆሙት/VREL ሃላፊው/N ፤/PUNC በአማራ/NP ክልል/N ሰሜን/N ሸዋ/N ዞንም/NC 1ሺ 288/NP አርሶ አደሮችን/N ያሳተፈ/VREL ዘመቻ/N **[በተከታታይ gold=ADJP pred=VP]** መካሄዱን/VN አመልክተዋል/V ።/PUNC  
  training tags of this word: {'VP': 2, 'NP': 3, 'ADV': 2}
- sent 1624: በኦሮሚያ/NP ክልል/N ባለፉት/VP 10/NUMCR አመታት/N **[አበረታች gold=N pred=ADJ]** የመሰረተ/NP የልማት/NP ውጤቶች/N ቢመዘገቡም/VP በአመራር/NP ብቃትና/NC በአመለካከት/NP ጥራት/N መጓደል/VN የተነሳ/VP የተፈለገውን/VREL እድገት/N ማምጣት/VN እንዳልተቻለ/VP የክልሉ/NP ምክር ቤት/N ምክትል ፕሬዚዳንት/N ገለጹ/V ።/PUNC  
  training tags of this word: {'ADJ': 19, 'N': 7}
- sent 4470: በመሆኑም/NP መራጩ/N ህዝብ/N ሳይሸማቀቅ/VP ያገለግሉኛል/V **[ያላቸውን gold=VP pred=VREL]** እጩዎች/N በሰላማዊና/NPC ዴሞክራሲያዊ/ADJ መንገድ/N መምረጡን/VN ገልጸዋል/V ።/PUNC  
  training tags of this word: {'VREL': 29, 'VP': 11, 'V': 1}

## 2. Unknown word (mapped to <UNK>)

Errors: 1489

Most common (gold -> predicted): N->NP (123), NP->N (94), VP->NP (88), NP->VP (86), VP->N (84)

- sent 4837: ውሳኔ/N ካገኙት/VP መካከል/PREP ግማሾቹ/N **[የተከሰሱባቸውን gold=VREL pred=NP]** ወንጀሎች/N ስለመፈጸማቸው/VP ቀርበው/V በማመናቸው/NP እስከ/PREP አሁን/ADV የታሰሩት/VREL በቂ/ADJ ሆኖ/AUX በመገኘቱ/NP እንዲፈቱ/N ሲደረግ/VP ፤/PUNC የተቀሩት/NP በፌዴራል/ADJP አቃቤ ህግ/N ምስክሮች/N ትፋተኝነታቸው/N ባለመረጋገጡ/VP በነጻ/NP እንዲሰናበቱ/VREL ችሎቱ/N የወሰነላቸው/VREL እንደሆኑ/VP ሰብሳቢው/N ገልጸዋል/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 1633: በአዳማ/NP ልዩ/ADJ ዞን/N የስብሰባ/NP አዳራሽ/N ለስድስት/NUMP ቀናት/N በሚካሄደው/VP የምክርቤቱ/NP ጉባኤ/N ባለፉት/VP አመታት/N የታዩት/VREL ድክመቶችን/N በመገምገም/NP የ1994/NUMP **[የምክርቤቱን gold=NP pred=VREL]** የስራ/NP እቅዶች/N ተወያይቶ/V በማእደቅና/VPC የተለያዩ/VREL ውሳኔዎችን/N ያስተላልፋል/V ተብሎ/V እንደሚጠበቅ/VP ዋልታ/N እንፎርሜሽን/N ማእከል/N ዘግቧል/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 1376: ዋልታ/N እንፎርሜሽን/N ማእከል/N ዛሬ/ADV ወደ/PREP ሆስፒታሉ/N ስልክ/N ደውሎ/N ፕሬዚዳንቱን/N እና/CONJ ሀኪሞቻቸውን/N ባነጋገረበት/VP ወቅት/N ሀኪሞቹ/N እንዳስታወቁት/VP የሳምባ/NP ብርድ/N ወይም/CONJ ኒሞኒያ/NP በሽታ/N **[ታመው gold=V pred=N]** ህክምና/N ላይ/PREP ያሉት/VREL ፕሬዚዳንት/N ግርማ/N በተሻለ/VP የጤንነት/VREL ሁኔታ/N ይገኛሉ/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 4839: በፌዴራል/NP አቃቤ ህግ/N የምስራቅ/NP ሀረርጌ/N ዞን/N ተወካይ/N አቶ/ADJ ግርማ ደገፋ/N በበኩላቸው/NP በተለያዩ/VP ምክንያቶች/N ክስ/N ሳይመሰረትባቸው/N ከቆዩት/VP 670/NUMCR እስረኞች/N መካከል/PREP 500/NUMCR የሚሆኑት/VREL ባለፉት/VP ሁለት/NUMCR ወራት/N ፍርድ/N ቤት/N በመቅረባቸው/NP ውሳኔ/N ማግኘታቸውን/VN ተቁመው/V ፤/PUNC የቀሪዎቹ/NP ጉዳይ/N ግን/CONJ **[እየተጣራ gold=V pred=N]** እንደሆነ/VP ገልጸዋል/V ።/PUNC  
  training tags of this word: {'VREL': 1}
- sent 5458: አስተባባሪው/N እንዳሉት/VP ባለፉት/VP አምስት/NUMCR ወራት/N 83/NUMCR ሴተኛ/NP አዳሪዎችና/NC ነዋሪዎች/N በራሳቸው/PRONP ፈቃድ/N ምርመራውን/N ያደረጉ/VREL ሲሆን/AUX ፤/PUNC ሴተኛ/NP አዳሪዎች/N በየሳምንቱ/NP ወደ/PREP ሆስፒታሉ/N እየቀረቡ/VP **[የአባላዘርና gold=NP pred=VPC]** ሌሎች/PRON ተላላፊ/ADJ በሽታዎች/N ምርመራ/N በማድረግ/NP ላይ/PREP ናቸው/AUX ።/PUNC  
  training tags of this word: none (unknown)
- sent 4231: በዚህም/PRONP መሰረት/N ከ524ቱ/NUMP ውስጥ/PREP **[እጅና gold=NC pred=VPC]** እግራቸው/VP የሽባነት/VREL ምልክት/N የታየባቸውና/NPC በሽታው/N ከሁለት/NUMP ወር/N ያላለፈው/VREL የ514ቱ/NUMP የአይነ ምድር/NP ናሙና/N ወደ/PREP ብሄራዊ/ADJ ቴና/N እና/CONJ ስነ -ምግብ/NP ምርምር/N እኒስቲትዩት/VP ተልኮ/V በመጀመሪያ/NP ዙር/N በአገር/NP ውስጥና/NC በውጪ/NP አገር/N በተደረገው/VP ምርመራ/N የአንዱ/VP የልጅነት/NP ልምሻ/N በሽታ/N መሆኑ/VN መረጋገጡን/VN አስረድተዋል/V ።/PUNC  
  training tags of this word: none (unknown)

## 4. Rare gold tag (< 300 training tokens)

Errors: 89

Most common (gold -> predicted): ADJC->NC (9), VC->NC (6), UNC->ADV (6), ADJPC->NPC (5), NUMPC->NUMP (5)

- sent 4031: በተለይም/ADV እትዮጵያ/N ከአባል/VP አገሮቹ/N ጋር/PREP ከፍተኛ/ADJ የንግድ/NP ልውውጥ/N የምታደርግ/VP በመሆኗ/NP አስመጪና/NC ላኪዎች/N ተመሳሳይ/ADJ እቃዎችን/N **[ከ12ቱም gold=NUMPC pred=NUMP]** አገሮች/N ጋር/PREP አወዳድረው/N ቅናሽ/N ያለውን/VREL እቃ/N ለመግዛትና/NPC የራሳቸውን/PRONP ለመሸጥ/NP እንደሚያስችላቸው/VP ተናግረዋል/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 4443: በደቡብ/NP ብሄሮች/N ፣/PUNC ብሄረሰቦችና/NC ህዝቦች/N ክልል/N በነገው/NP እለት/N በሚካሄደው/VP የቀበሌ/NP ምክር ቤት/N አባላት/N ምርጫ/N ህዝቡ/N **[በተረጋጋና gold=ADJPC pred=NPC]** በሰላማዊ/ADJP መንገድ/N ይወክለኛል/VP ያለውን/VREL እንዲመርጥ/VP የደቡብ/NP እትዮጵያ/N ህዝቦች/N ዴሞክራዊያዊ/ADJ ግንባር/N ተየቀ/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 2226: ሚኒስትሩ/N ይህን/PRON ያስታወቁት/VREL በኢትዮጵያ/NP መገናኛ/N ብዙሃን/N ማሰልጠኛ/N እንስቲትዩት/N **[የሚታተመውና gold=VC pred=VPC]** ዛሬ/ADV ለንባብ/NP ከበቃው/VP ሀሌታ/NP ጋዜጣ/N ጋ/PREP በመስሪያ/NP ቤታቸው/N በመገናኛ/NP ብዙሃን/N ላይ/PREP ስላለው/VP ራእይና/N ስለ/PREP ቀጣይ/ADJ የስራ/NP እቅድ/N ባካሄዱት/VP ቃለ ምልልስ/N ነው/AUX ።/PUNC  
  training tags of this word: none (unknown)
- sent 482: ባለፈው/NP አመት/N በ7/NUMP ነጥብ/N 5/NUMCR ሚሊየን/NUMCR ብር/N ወጪ/N ያስገነባቸው/VREL ፕሮጀክቶች/N 71/NUMCR ሺ/NUMCR 400/NUMCR ነዋሪዎችን/N ተጠቃሚ/N ማድረጋቸውን/VN በኢትዮጵያ/NP **[ማሀበራዊና gold=ADJPC pred=NC]** ተሃድሶ/N ልማት/N ፈንድ/N ድሬዳዋ/N ቅርንጫፍ/N ስህፈት/N ቤት/N ገለጸ/V ።/PUNC  
  training tags of this word: {'ADJC': 7, 'ADJP': 1, 'ADJ': 1, 'NC': 2}
- sent 4146: በተለይ/ADV አትሌት/N ሚሊዮን/NUMCR ወልዴና/NC አትሌት/N አሰፋ መዝገቡ/N ብሄራዊ/ADJ ቡድናችን/N **[በምስራቅና gold=ADJPC pred=NPC]** መካከለኛው/ADJ አፍሪካ/N ዋንጫ/N ያስመዘገበውን/VREL ውጤት/N አስመልክተው/VP ዛሬ/ADV ለዋልታ/NP ኢንፎርሜሽን/N ማእከል/N እንዳሉት/VP ከቅርብ/ADJP ጊዜ/N ወዲህ/PREP እየተሻሻለ/V የመጣው/VREL የእግር/NP ኳስ/N እድገት/N እንዲጠናከር/VP ትኩረት/N ሊደረግ/VP ይገባል/V ።/PUNC  
  training tags of this word: {'NPC': 5, 'NC': 1}
- sent 12: በመሆኑም/NPC በአደጋው/NP ህይወታቸውን/N ላጡ/VP አሜሪካውያንና/NC ለወደመው/NP ንብረት/N ሀዘናቸውን/N **[በራሳቸውና gold=PRONPC pred=NPC]** በኢትጵያ/NP ህዝብ/N ስም/N የገለጹት/VREL ፕሬዚዳንቱና/NC ተቅላይሚኒስትሩ/NP አሸባሪዎችን/N በመዋጋት/NP በኩል/PREP መንግስት/N ከአሜሪካ/NP ጎን/PREP እንደሚቆም/VP አረጋግጠዋል/V ።/PUNC  
  training tags of this word: {'NPC': 1}

## 5. First-order limit (previous tag predicted correctly, known word, error)

Errors: 1334

Most common (gold -> predicted): VP->VREL (111), N->ADJ (107), NP->VP (71), VP->NP (65), ADJ->N (50)

- sent 5232: በኮሚሽኑ/NP የህዝብ ግንኙነት/NP ሃላፊ/N አቶ/ADJ ቻላቸው/N ታረቀኝ/N እንደገለጹት/VP ባለለፈው/NP ረብእ/N የተደረገው/VREL ስምምነት/N በደሴ/NP ከተማ/N ወላጅ አልባ/N ሆነው/V ለጎዳና/NP የተጋለጡ/VREL 300/NUMCR ህጻናትን/N ለመንከባከብና/NPC ለ252/NUMP የህጻናት/NP አሳዳጊዎችና/NC ደሃ/N የሀብረተሰብ/NP ክፍሎች/N ብድር/N ለመስጠት/NP የሚረዳ/VREL **[ነው gold=V pred=AUX]** ።/PUNC  
  training tags of this word: {'AUX': 493, 'V': 50, 'PREP': 1, 'N': 1}
- sent 6143: ጽህፈት ቤቱ/N መስኖዎችን/VN በመገንባትና/NPC በመጠገን/NP በሚያደርገው/VP የገንዘብ/NP ድጋፍ/N ብቻ/ADV ሳይወሰን/N ለተወሰነ/VREL ጊዜ/N የመስኖ/NP አክስቴንሽን/N ድጋፍ/N በመስጠት/NP በወረዳዎቹ/NP የጀመረውን/VREL እንቅስቃሴ/N ወደ/PREP ሌሎችም/PRON ወረዳዎች/N በማስፋት/VP የአርሶ አደሩን/NP ህይወት/N **[ለመለወጥ gold=NP pred=VP]** ማቀዱን/VN ከአቶ/NP በጋሻው/NP ገለጻ/N ለመረዳት/VP ተችሏል/V ።/PUNC  
  training tags of this word: {'VP': 3, 'NP': 5}
- sent 7687: በቢሮው/NP የተፈጥሮ/NP ሃብት/N ልማትና/NC ትበቃ/N መምሪያ/N ተወካይ/N አቶ/ADJ እንደግ/N ድረስ/PREP ዛሬ/ADV እንደገለጹት/VP ቢሮው/N ከብሄራዊ/ADJP የዱር/NP እንስሳት/N ልማትና/NC ትበቃ/N ድርጅት/N ጋር/PREP በመተባበር/NP ካለፈው/VP አመት/N አጋማሽ/N ወዲህ/PREP በክልሉ/NP 20/NUMCR ወረዳዎች/N **[እያካሄደ gold=VP pred=V]** ያለው/VREL ትናት/N በወረዳዎቹ/NP ያሉት/VREL የዱር/NP እንስሳትና/NC አእዋፋት/N በአይነትና/NPC በመጠን/NP ለመለየት/NP የሚያስችል/VREL ነው/AUX ።/PUNC  
  training tags of this word: {'V': 22, 'VREL': 4, 'VP': 8}
- sent 1705: የዞኑ/NP ትምህርትመምሪያ/N የትምህርት/NP ፕሮግራሞችና/NC ሱፐርቪዥን/N ቡድንመሪ/NP አቶ/ADJ ደስታ/N ከበደ/N እንዳሉት/VP **[ደግሞ gold=PREP pred=CONJ]** በዞኑ/NP ለቴክኒክና/NPC ሙያ/N ማሰልጠኛነት/N የተመረጠው/VREL የወልዲያ/NP የክህሎት/VREL ማሰልጠኛ/N ማእከል/N በማሽነሪና/NPC በሰው/NP ሃይል/N ቢደራጅም/VP የላሊበላ/N የሙያ/NP ማሰልጠኛ/N ማእከል/N ግን/CONJ የመምህራን/NP እጥረት/N አጋጥሞታል/V ።/PUNC  
  training tags of this word: {'ADV': 21, 'V': 8, 'PREP': 27, 'CONJ': 57, 'ADJ': 1, 'NP': 7}
- sent 1339: አያይዘውም/VC በክልሉ/NP ፖሊስ ኮሚሽን/N ስር/PREP የአደገኛ/ADJ እጾችና/NC መድሃኒቶች/N መቆጣጠሪያ/N ኑስ/ADJ ክፍል/N ከተቋቋመ/VP **[ወዲህ gold=PRONP pred=PREP]** አንድ/NUMCR ጊዜ/N ብዛት/N ያለው/VREL ካናቢስና/NC ሁለት/NUMCR ትቅል/ADJ ኮኬይን/N ጉዳዩ/N ከሚመለከታቸው/VP መ/ቤቶች/N ጋር/PREP በመሆን/NP ፖሊስ/N የማቃጠል/NP //PUNC የማስወገድ/NP //PUNC ስራ/N ማከናወኑን/VN ገልጸዋል/V ።/PUNC  
  training tags of this word: {'ADJ': 1, 'PREP': 41, 'PRONP': 18, 'PRON': 1, 'ADV': 3}
- sent 2453: እኒስቲትዩቱ/N በቀጣዩ/ADJP የፈረንጆች/NP አመት/N የሴቶችን/NP የውሳኔ/NP ሰጪነት/N ሊያሳድጉ/VP **[የሚችሉ gold=VP pred=VREL]** ስልጠናዎችን/N በስነ-ተዋልዶ/NP ጤና/N አገልግሎት/N ዙሪያ/PREP በስፋት/NP እንደሚሰጥና/VPC በመስክ/NP ላይ/PREP የተዘጋጁ/VREL ትናቶችን/N በመጽሀፍ/NP መልክ/N በማዘጋጀት/NP ለሚመለከታቸው/VREL አካላት/N እንደሚያሰራጭ/N ጠቁመዋል/V ።/PUNC  
  training tags of this word: {'VREL': 13, 'VP': 5}

## 6. Tokenisation: multi-word or punctuation-glued token

Errors: 265

Most common (gold -> predicted): NP->N (43), N->NP (42), NUMCR->NP (29), NUMP->NP (18), N->NUMCR (17)

- sent 5369: በጋምቤላ/NP ክልል/N በአራት/NUMP ወረዳዎች/N በኤድስና/VPC ሌሎች/PRON ምክንያቶች/N **[ወላጅ አልባ gold=N pred=ADJ]** የሆኑ/VREL 480/NUMCR ህጻናት/N አሰባስቦ/V በመረዳት/NP ላይ/PREP መሆኑን/VN ተስፋ/N ድርጅት/N አስታወቀ/V ።/PUNC  
  training tags of this word: {'N': 1, 'ADJ': 4}
- sent 4052: የሃይማኖት/NP ድርጅቶች/N ፈቃዱን/N **[ከእህፈት ቤቱ gold=NP pred=N]** የወሰዱት/VREL ህጋዊ/ADJ ሆነው/V እና/CONJ ለራሳቸው/NP አካሄድ/N ምቹ/ADJ ሁኔታን/N ለመፍጠር/NP እንጂ/CONJ ሳይመዘገቡና/NC ፈቃድ/N ሳይወስዱ/VP እምነትና/VPC አመለካከታቸውን/N በነጻነት/NP ማራመድ/N እንደሚችሉም/VP ሃላፊው/N ጨምረው/V ገልጸዋል/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 3313: በደቡብ/NP ወሎ/N ዞን/N ለምግብ/NP እህል/N እጥረት/N ለተጋለ ጡ/NUMCR 472 ሺ 790/NUMCR ተረጂዎች/N **[59 ሺ 97 gold=NUMCR pred=NP]** ኩንታል/N የጥቅምትና/NPC ህዳር/N ወር/N ቀለብ/N መከፋፈሉን/VN በአማራ/NP መልሶ/N ማቋቋምና/NC ልማት/N ድርጅት/N /አመልድ//N የዞኑ/NP ማስተባበሪያ/N ጽህፈት/N ቤት/N የእርዳታና/NPC ሎጀስቲክ/NP ጸሀፊ/N አቶ/ADJ ከድር/N መኮንን/N ገልጸዋል/V ።/PUNC  
  training tags of this word: none (unknown)
- sent 840: በቅርቡ/NP በአሜሪካ/NP ከደረሰው/VP የአሸባሪዎች/NP ጥቃት/N በኋላ/NP ወደ/PREP አሜሪካ/N ኢንዲበሩ/VP **[በግንባር ቀደምነት gold=NP pred=N]** ከተፈቀደላቸው/VP አየር መንገዶች/NP መካከል/PREP የኢትዮጵያ/NP አየር መንገድ/N አንዱ/NUMCR ኢንደሆነ/VP መገለጹ/VN ይታወሳል/V ።/PUNC  
  training tags of this word: {'NP': 1}
- sent 351: ከተሞቹን/NP ለማስዋብ/N የየከተሞቹ/NP ማዘጋጃ/N ቤቶችና/NC ባለሀብቶች/N የገንዘብ/NP ድጋፍ/N እንደሚያደርጉና/VPC ፈቃደኛ/ADJ ወጣቶችም/NC በጉልበት/NP እንደሚረዱ/VP ጠቁሞ/V ፤/PUNC በሚቀጥሉት/VP 2/NUMCR አመታት/N ውስጥ/PREP ከተሞቹ/NP ንእህናቸውን/N **[ሙሉ በሙሉ gold=NP pred=ADV]** እንደሚጠብቁ/VP አስረድቷል/V ።/PUNC  
  training tags of this word: {'NP': 3, 'ADJP': 1, 'ADV': 11, 'ADJ': 2, 'N': 3, 'PRONP': 11}
- sent 4675: **[ቀደም ሲል gold=VP pred=ADV]** የነበረው/VREL የልማት/NP መርሀ-ግብር/N ምርትና/NC ምርታማነትን/N ማሳደግ/VN ላይ/PREP ትኩረት/N እንዳደረገ/VP ገልጸው/V ፤/PUNC ይህን/PRON በማሻሻል/NP በቀጣዩ/VP የአምስት/NUMP አመት/N የልማት/NP መርሀ-ግብር/N ገበያን/N መሰረት/N ያደረገ/VREL የግብርና/NP ልማት/N ለማካሄድ/NP ስትራቴጂዎች/N ተነድፈው/VP እንቅስቃሴ/N እንደተጀመረ/VP ተቁመዋል/V ።/PUNC  
  training tags of this word: {'VP': 44, 'ADV': 14, 'ADJ': 2, 'NP': 7}

## 7. Smoothing: alpha = 1 vs alpha = 0.001

Accuracy with alpha=1: 0.8170; with alpha=0.001: 0.8485. Tokens fixed by the smaller alpha: 1110; broken: 441.

Most common alpha=1 errors fixed (gold -> alpha=1 prediction): VP->NP (50), NPC->NP (43), ADJ->N (42), VREL->NP (41), VREL->VP (37), NUMP->NP (35)

Unknown-word share among fixed tokens: 23.51%

- sent 5605: የዞን እና/NP የክልል/NP መዋቅር/N ዋና/ADJ ስራ/N አቅም/N ግንባታ/N ፣/PUNC የከተማ/NP ልማትና/NC ኢንዱስትሪ/N ልማት/N መመሪያዎችን/N የማዘጋጀትና/NP አጠቃላይ/N የእቅድ/NP አቅጣጫዎችን/N መቀየስ/VN ኢንዲሆን/VP **[ማድረግ gold=VN pred=V]** ፣/PUNC ይህንን/NP አቅም/N በሚያጠናክር/VP አቅጣጫ/N መንቀሳቀስ/VN አስፈላጊ/N መሆኑን/VN መግለጫው/N አመልክቷል/V ።/PUNC (alpha=0.001 predicts VN)
- sent 2436: ከተቋሞቹና/NP ድርጅቶቹ/N መካከል/PREP የአዲስ አበባ/NP ዩኒቨርስቲ/N ፣/PUNC የኮተቤ/NP መምህራን/N ኮሌጅ/N ፣/PUNC የኢትዮጵያ/NP ቀይ/ADJ መስቀል/N ማሀበር/N ፣/PUNC የአዲስ አበባ/NP ወጣቶች/N ዴሞከራሲያዊ/ADJ ማሀበር/N ፣/PUNC የሰው/NP ልጆች/N ልማት/N ማእከል/N እና/CONJ የተቀናጀ/VREL የኤድስ/NP መከላከያና/NC መቆጣጠሪያ/N ድርጅት/N እንደሚገኙበት/VP **[ከተጠባባቂ gold=ADJP pred=ADJ]** ሃላፊው/N ገለጻ/N ለመረዳት/VP ተችሏል/V ።/PUNC (alpha=0.001 predicts ADJP)
- sent 442: በተለይ/ADV አምስት/NUMCR በሮች፣/NP 614/NUMCR መንገዶችና/NUMCR 4ሺ/NUMCR ቤቶችን/N ያካተተውና/VREL በ16ኛው/NUMP **[መቶ gold=NUMCR pred=N]** ክፍለ ዘመን/N የተሰራው/VP የጀጎል/NP ግንብ/NP አጥሮች/N እየፈራረሱ/VP እና/CONJ ግለሰቦች/N በፈለጉበት/NP አቅጣጫ/N በር/N እያወጡለት/VP የጥንታዊነት/NP አሻራውን/N እያጣ/V እንደሚገኝ/VP ጠቁመዋል/V ።/PUNC (alpha=0.001 predicts NUMCR)
- sent 4669: የግብርና/NP ምክትል/N ሚኒስቴር/N አቶ/ADJ ገብረመድህን/N በላይ/PREP እንደገለጹት/VP አዲሱ/ADJ የግብርና/NP ሚኒስቴር/N መዋቅራዊ/ADJ አደረጃጀት/N የተቀናጀ/VREL የግብርና/NP ልማት/N ለመቅረእና/NPC ተግባራዊ/ADJ ለማድረግ/NP እንዲሁም/PRONP በመዋቅሩ/NP የሚሰባሰበው/VREL የሰለጠነ/NP ባለሙያ/N **[ቀልጣፋና gold=ADJC pred=N]** ውጤታማ/ADJ ስራ/N ለመስራት/NP የሚያስችል/VREL ነው/AUX ።/PUNC (alpha=0.001 predicts ADJC)
- sent 4716: በዚሁ/PRONP ዘርፍ/N የአካባቢ/NP እንክብካቤ/N ስልት/N በሚፈለገው/VP አቅጣጫ/N በስራተ ትምህርት/N የማካተቱ/NP ሂደትም/N **[የመደበኛ gold=ADJP pred=V]** ትምህርቱ/PUNC የምዘና/NPC ጥናት/N እንደተጠናቀቀ/VP እንደሚቀጥል/VP አቶ/ADJ ጌታቸው/N ተናግረዋል/V ።/PUNC (alpha=0.001 predicts ADJP)
- sent 4082: የአርታው/NP ቡድን/N ፣/PUNC አል-ኢትሀድ አል-እስላሚ/NP እና/CONJ አልቃይዳ/N ያላቸውን/VREL ግንኙነት/N የሚያጋልጥ/NP ሰነድ/N ይፋ/N ወጣ/NP አል-ሀያት/N ጋዜጣ/N ቡድኖቹ/N ተንካራ/ADJ ግንኙነት/N **[አላቸው gold=V pred=VP]** ይላል/V ።/PUNC (alpha=0.001 predicts V)

## 3. Domain shift: WIC news -> GPAC

<UNK> rate: WIC test 18.49% vs GPAC 36.30%.

Predicted-tag sequences in GPAC sentences with many unknown words (inspect by hand):

- GPAC 407: ድጋጤዬ/UNC* ጠፍቶ/NP* ወዲያው/N* ስረጋጋ/VP* ይሰማኛል/V* ።/PUNC
- GPAC 368: አነ/NP* ዳህን/N* ወሰላም/NC* በጸጋሁ/NP* ለእግዚነ/VREL* ፀባኦት/N* ወበስዕለት/N* ለእግዚእትነ/VP* ወላዲተ/NP* ሕይወት/N ።/PUNC
- GPAC 38: ራሴ/N* ለራሴ/NP* የዘረፍኩት/VREL* ቅኔ/N* ሚስጢሩ/VP* ሲገለጥ/VP* አንድ/NUMCR እኔን/N* መሆኔ/V* !/PUNC
- GPAC 19: ትንሽ/NP* ቆይቶ/N* ስልኩን/N* ዘጋው/V* ።/PUNC
- GPAC 307: ተዋሕዶ/N ብረሳሽ/N* ቀኜ/ADJ* ትርሳኝ/N* ባላስብሽም/VP* ምላሴ/N* ከጉረሮየ/VP* ይጣበቅ/V* !/PUNC
- GPAC 446: እስክበሰብስ/N* ድረስ/PREP እዚሁ/VP* እኖራለሁ/VP* እንጂ/CONJ አለና/NC* ፒፓውን/N* ለኩሶ/NP* ጭሱን/N* ሽቅብ/N* ይለቅ/VP* ጀመር/V* ።/PUNC
- GPAC 348: በሴረኞች/NP* የተተበተበ/NP* ሴራ/N* የተጨናገፈውና/NPC* ተመልሶ/N* ለህዝባችን/NP* ሸክም/N* የሆነውና/NPC* እስከዚህች/N* ሰከንድ/N* ድረስ/PREP ዋጋ/N እያስከፈለን/N* ያለው/VREL ለምንድ/N* ነው/AUX ?/PUNC*
- GPAC 302: ልጆች/N የጠፉ/VP* መስሏት/VN* እየፈለገች/V* የመጣችው/VREL* የመሠረት/NP* እናት/VP* ልጇን/N* በክፍሉ/VP* ግድግዳ/NP* ቀዳዳ/N* አጮልቃ/N* ክፍል/N ውስጥ/PREP ተቀምጦ/V* አየችው/V* ።/PUNC

(* = unknown word)

## Summary

| category | errors | % of all test errors |
|---|---|---|
| 1. Ambiguous known word (seen with >= 2 tags in training) | 1510 | 46.9 |
| 2. Unknown word (mapped to <UNK>) | 1489 | 46.3 |
| 4. Rare gold tag (< 300 training tokens) | 89 | 2.8 |
| 5. First-order limit (previous tag predicted correctly, known word, error) | 1334 | 41.4 |
| 6. Tokenisation: multi-word or punctuation-glued token | 265 | 8.2 |

Categories overlap, so the shares do not sum to 100%.
