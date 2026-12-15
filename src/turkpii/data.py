"""Word lists used by the gazetteer name detector.

All entries are lowercase using Turkish rules. You can extend them per
detector with ``GazetteerNameDetector(extra_names=..., extra_stopwords=...)``.
"""

from __future__ import annotations


def _words(block: str) -> frozenset[str]:
    return frozenset(block.split())


#: Common Turkish given names (male and female).
FIRST_NAMES = _words(
    """
    abdullah abdulkadir abdurrahman adem adil adnan ahmet akif akın ali alican alp
    alper alparslan anıl arda arif aslan atakan atilla aydın ayhan aykut baha
    bahadır baki barış batuhan battal bayram berat berk berkay berke bilal bora
    burak burhan bülent cafer can celal cem cemal cemil cengiz cenk cihan cihangir
    coşkun cüneyt çağan çağatay çağdaş çağlar çetin davut deniz derviş doğan doğukan
    doruk durmuş ebubekir ecevit efe egemen ekrem emin emir emirhan emre ender engin
    enes ercan erdal erdem erdoğan eren erhan erkan erol ersin ertan ertuğrul ertürk
    eyüp fahri faruk fatih ferhat ferit fevzi fikret furkan gökay gökhan göktuğ
    güray gürkan güven habib hakan hakkı halil halit haluk hamdi hamza harun hasan
    haşim hayati haydar hikmet hilmi hulusi hüseyin hüsnü ibrahim ihsan ilhan ilker
    ilyas ismail ismet izzet kaan kadir kadri kamil kazım kemal kenan kerem kerim
    koray korhan kubilay kudret kutay levent lütfi mahmut mazhar mehmet melih mert
    mesut metehan metin mithat muammer muhammed muhammet muharrem murat musa mustafa
    muzaffer mücahit müslüm naci nadir nail namık nazım necati necdet necip nedim
    nevzat nihat nuri numan nurettin oğuz oğuzhan okan oktay onur orhan osman ozan
    ömer önder özcan özgür özkan polat ramazan rasim recep refik reşat rıdvan rıza
    rüştü sabri sadık sadullah sait salih samet savaş sedat selahattin selçuk selim
    semih serdar serhat serkan sezgin sinan suat sungur süleyman şahin şakir şenol
    şevket şükrü taha tahir talat tamer tan taner tanju tarık tayfun tayyip tekin
    timur tolga tuncay tuğrul turan turgut tülay ufuk uğur umut utku vahit vedat
    veli volkan yahya yakup yasin yavuz yaşar yiğit yılmaz yunus yusuf yücel zafer
    zeki ziya

    ayşe fatma emine hatice zeynep elif meryem şerife zehra sultan hanife merve
    özlem esra yasemin hülya leyla büşra sevgi gül sibel aysel ayten aynur ayla
    ayfer aylin ayşegül ayşenur aslı asuman aysun aybike bahar banu başak belgin
    belma beyza bilge birgül burcu buse cansu canan ceren ceyda cemile cennet damla
    defne demet derya didem dilara dilek dilan dilber duygu dudu ebru ece eda
    ezgi feride figen filiz funda fulya gamze gizem gonca gökçe gülay gülsüm gülşen
    gülten güler günay gülnur hacer hande hale halime hamide handan havva hayriye
    hilal hira ilayda ilknur ipek irem kader kadriye kevser kübra lale latife
    lütfiye melek melike melis meltem mine mukaddes müge münevver nalan naz nazan
    nazlı nebahat necla nergis neslihan nesrin neşe nevin nihal nilay nilgün nur
    nuray nurcan nurhan nursel nurten oya öykü özge pakize pelin pembe perihan
    pınar rabia rana reyhan rukiye rumeysa saadet sabiha sacide safiye saliha seda
    sedef selda selen selin selma sema semra serap serpil sevda sevil sevim sevinç
    seyhan sinem songül su sude sueda sümeyye şaziye şebnem şenay şeyma şule tuba
    tuğba tuğçe tülin türkan ümmü ümran yağmur yeliz yeşim yıldız zerrin zübeyde
    zümra ilkay ozge ozlem nisa nehir eylül ela asya azra duru defne melisa
    """
)

#: Given names that are also everyday words. They are only accepted when
#: followed by another capitalised word (a surname) or a title.
AMBIGUOUS_NAMES = _words(
    """
    aslan aydın barış bahar can cennet damla deniz derya doğan doruk dudu dilek
    ece efe eda gül güler güven hayati ipek kader lale melek naz nur nehir pembe
    pınar sevgi sevinç sultan su sungur tan umut ufuk yağmur yıldız yılmaz yücel
    zafer polat savaş şahin özgür önder umut ümit kudret neşe hale kevser
    """
)

#: Titles written before a name ("Sayın Yılmaz", "Prof. Dr. Ayşe Demir").
TITLES_BEFORE = (
    "Sayın",
    "SAYIN",
    "Sn.",
    "Bay",
    "Bayan",
    "Dr.",
    "Prof.",
    "Doç.",
    "Av.",
    "Uzm.",
    "Öğr. Gör.",
    "Arş. Gör.",
    "Yrd. Doç.",
    "Op. Dr.",
    "Dt.",
    "Mr.",
    "Mrs.",
    "Ms.",
)

#: Honorifics written after a name ("Ahmet Bey", "Demir Hanım").
HONORIFICS_AFTER = _words("bey beyefendi hanım hanımefendi hoca hocam abi abla")

#: Title and role words that are never names themselves.
TITLE_WORDS = _words(
    """
    sayın sn bay bayan dr prof doç av uzm öğr gör arş yrd op dt mr mrs ms müh
    müdür başkan rektör dekan doktor avukat öğretmen komiser hemşire memur
    sekreter şef koordinatör uzman genel değerli kıymetli sevgili
    """
)

#: Words that mean a capitalised sequence is an organisation or place, not a
#: person ("Ahmet Yesevi Üniversitesi", "Deniz Kuvvetleri").
NON_PERSON_WORDS = _words(
    """
    üniversitesi üniversite fakültesi enstitüsü okulu lisesi koleji caddesi cadde
    sokak sokağı bulvarı mahallesi mahalle meydanı parkı köprüsü hastanesi
    bankası bank holding şirketi derneği vakfı kuvvetleri camii camisi tüneli
    havalimanı limanı istasyonu stadı stadyumu salonu bakanlığı müdürlüğü
    başkanlığı belediyesi valiliği kaymakamlığı a.ş ltd şti teknopark kampüsü
    binası apartmanı sitesi
    """
)

#: Uppercase tokens that are acronyms, not surnames.
ACRONYMS = _words("tc tckn iban tel gsm fax faks pdf no nr ad soyad kvkk sgk")

#: Province and major city names. A name never runs on into one of these, so
#: "Ali Ankara'ya gitti" masks only "Ali".
PLACE_NAMES = _words(
    """
    adana adıyaman afyon afyonkarahisar ağrı aksaray amasya ankara antalya ardahan
    artvin balıkesir bartın batman bayburt bilecik bingöl bitlis bolu burdur
    bursa çanakkale çankırı çorum denizli diyarbakır düzce edirne elazığ erzincan
    erzurum eskişehir gaziantep giresun gümüşhane hakkari hatay ığdır ısparta
    isparta istanbul izmir kahramanmaraş karabük karaman kars kastamonu kayseri
    kırıkkale kırklareli kırşehir kilis kocaeli konya kütahya malatya manisa mardin
    mersin muğla muş nevşehir niğde ordu osmaniye rize sakarya samsun siirt sinop
    sivas şanlıurfa şırnak tekirdağ tokat trabzon tunceli uşak van yalova yozgat
    zonguldak türkiye almanya avrupa kadıköy beşiktaş üsküdar şişli
    bakırköy eminönü karaköy taksim
    """
)
