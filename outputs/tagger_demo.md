# Tagger demonstration on sentences not in WIC

Command: `python -m src.tagger "<sentence>"` (same output as below).

## 1. ኢትዮጵያ በአፍሪካ ቀንድ የምትገኝ አገር ናት።

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| ኢትዮጵያ | N |  |
| በአፍሪካ | NP |  |
| ቀንድ | N |  |
| የምትገኝ | VP | <UNK-Sኝ> |
| አገር | N |  |
| ናት | V | <UNK-Sት> |
| ። | PUNC |  |

## 2. የአዲስ አበባ ከተማ አስተዳደር አዲስ የመንገድ ፕሮጀክት አስጀመረ።

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| የአዲስ | NP | <UNK-Pየ-Sስ> |
| አበባ | N |  |
| ከተማ | N |  |
| አስተዳደር | N |  |
| አዲስ | ADJ |  |
| የመንገድ | NP |  |
| ፕሮጀክት | N |  |
| አስጀመረ | V |  |
| ። | PUNC |  |

## 3. ገበሬዎቹ በዚህ አመት ከፍተኛ ምርት ሰበሰቡ።

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| ገበሬዎቹ | N | <UNK-Sቹ> |
| በዚህ | PRONP |  |
| አመት | N |  |
| ከፍተኛ | ADJ |  |
| ምርት | N |  |
| ሰበሰቡ | V | <UNK-Sቡ> |
| ። | PUNC |  |

## 4. ዛሬ ጠዋት በከተማዋ ከባድ ዝናብ ዘነበ።

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| ዛሬ | ADV |  |
| ጠዋት | VP | <UNK-Sት> |
| በከተማዋ | NP |  |
| ከባድ | ADJ |  |
| ዝናብ | N |  |
| ዘነበ | N |  |
| ። | PUNC |  |

## 5. ዶክተሩ ለታካሚዎቹ መድሃኒት በነፃ ሰጣቸው።

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| ዶክተሩ | N |  |
| ለታካሚዎቹ | NP | <UNK-Pለ-Sቹ> |
| መድሃኒት | N |  |
| በነፃ | NP |  |
| ሰጣቸው | V | <UNK-Sው> |
| ። | PUNC |  |

## 6. ተማሪዎቹ ፈተናውን በጥሩ ውጤት አለፉ፡፡

In WIC: no

| word | predicted tag | <UNK> symbol |
|---|---|---|
| ተማሪዎቹ | N |  |
| ፈተናውን | N |  |
| በጥሩ | NP | <UNK-Pበ-Sሩ> |
| ውጤት | N |  |
| አለፉ | V |  |
| ። | PUNC |  |

