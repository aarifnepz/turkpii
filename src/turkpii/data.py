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

    abdurrahim abdülhamit abdülkadir abdülkerim abdülsamet abidin adile adviye afife
    ahsen ajda akay alaattin alaettin alara aleyna alişan aliye almila alperen altan
    altuğ andaç arman asım aslıhan asude atalay atıf atila avni ayberk ayça aydan
    aygül aygün aykan aysu ayşan ayşin aytaç aytekin azize azmi bahattin bahri baran
    batu bedia bedirhan bedri behçet behiç behiye bekir bektaş belkıs bengisu bengü
    beren berfin berfu beril berivan berna berrin bersu besim besime betül bihter
    bilgehan bilgin binnaz binnur bircan birkan birsen buğlem buğra burçak burçin
    burhanettin bünyamin cahide cahit caner cansın cavit celalettin cemalettin cemre
    cevat cevdet cevriye ceylin cihad cihat cumali çağla çiğdem demirhan devran
    dilaver dilay dilruba dilşad dinçer durali ebrar edanur edip efekan efsun elanur
    elçin elifnur elvan elvin emel emircan emrah emrullah enise enver eray ercüment
    erdinç ergün erkin erkut erman ersan ersel ersoy ertem ertunç esat esengül esin
    eslem esma eşref ethem eymen eyüphan fadik fadime fahrettin fahriye faik fatmanur
    fazıl fehim fehmi feray ferda ferhan feridun ferruh ferzan fethi fevziye feyyaz
    feyza feyzullah fırat fikriye firdevs fuat füsun gazanfer gökalp gökberk gökmen
    göknur göksel görkem gözde gülbahar gülcan gülçin gülden gülfem gülhan gülistan
    gülizar gülnaz gülnihal gülperi gülru gülsen gülseren gülşah güngör güniz günseli
    gürbüz gürcan gürhan gürol gürsel güzide güzin habibe hafize hafsa haldun halenur
    halide halis hamdiye hami hamit hamiyet hasibe haşmet havvanur hayrettin hayrullah
    hayrunnisa hayrünnisa hazal helin hıdır hicran hidayet hulki hüma hümeyra hürrem
    hüsamettin hüsniye hüsrev ılgın ışıl ışılay iclal idil idris iffet ikbal ikra
    ilhami imran irfan isa ishak ismihan izel jale jülide kağan kamer kamile kamuran
    kayahan kayra keriman kerime kezban keziban kıvanç korkut köksal kutlay kürşad
    kürşat lamia leman lokman lütfullah lütfü macide mahir makbule mebrure mehmed
    mehtap melahat melda meliha merih meral mertcan mesude mete mevlüde mevlüt meyra
    mihriban mihrimah mina mira miray mualla muazzez muhittin muhlis muhsin mukadder
    munise murathan müberra mücella müfide müfit müjdat müjgan mükerrem mükremin mümin
    mümine mümtaz münir münire mürsel mürüvvet müslime müşerref müzeyyen nabi naciye
    nadide nadire nadiye naile naim naime naşide nazife nazire nazmi nazmiye nebi
    nebile nebiye necibe necmettin necmi necmiye nefise nejat neriman nermin nesibe
    nesimi neslişah nevra nevriye nezahat nezih nezihe nigar nihan nilhan nilsu
    nilüfer nisanur niyazi nizamettin nuh nurcihan nurdan nurgül nurhayat nuriye
    nursen nursena nurşah nurşen nurullah nüket nükhet ogün oğulcan oğuzcan olcay onat
    onurcan orçun orkun orkut oytun ömercan özay özden özer özkul öznur pelinsu perran
    pervin piraye rafet rahime rahmi rahmiye rahşan raif ramiz rasime raşit rauf
    ravza raziye recai refika reha remzi remziye resul reyyan rıfat rifat rojda rojin
    ruhi ruhsar ruken rüstem rüveyda sabahat sabahattin sadettin sadrettin sadriye
    safa saffet saim saime sakine salim sami samim samiye sanem sarp seçil sefa seher
    selami selcan selinay selman semanur semiha semiramis sena senanur senem sennur
    sercan seren serhan serra sertaç sevcan sevilay sevtap seyfettin seyfi seyfullah
    seyit seyithan sezai sezen sezer sıdıka sıla sırma sıtkı simay soner suavi
    sudenaz suna suzan süha süheyla sümeyra süreyya şaban şadi şadiye şahap şahika
    şehnaz şehriban şemsettin şemsi şener şengül şeniz şennur şerafettin şerif şermin
    şevki şevval şeyda şinasi şuayip şuheda şükran şükriye tacettin tahsin talha
    tansel tansu tanzer tarkan tayfur taylan tayyar tayyibe teoman tevfik tezcan
    timuçin toygar tuana tuğberk tuğcan tunahan tuncer turgay turhan türkay türker
    uğurcan ulvi ulviye umay umutcan ümmügülsüm ümmühan ünal ünsal üzeyir vahap vahide
    vasfi vasfiye vecihi vehbi veysel veysi vildan vural yağız yalçın yaren yasemen
    yasir yekta yelda yener yıldıray yiğitcan yurdagül yurdanur yüksel yüsra zahide
    zahit zarife zekai zekeriya zekiye zeliha zerda zeynel zinnur zuhal zühal zühtü
    zülal züleyha zülfikar zülfiye zülfü

    ada altay aras arzu ata aziz başar berrak buket candan ceylan cumhur çağrı çınar
    devrim dicle doğa doğuş döndü duran dursun ekin ergin esen evren evrim fazilet
    ferdi fidan galip gaye gönül güneş hacı halim hasret hazar ırmak ışık ilke inan
    inci iskender kardelen kıvılcım kıymet mazlum mercan meriç miraç müjde nimet olgun
    ömür öner özen özgül özgün poyraz rüya rüzgar seçkin servet simge şafak şeref
    şirin talip tufan tugay tuğra tuna tunç ulaş uygar ülkü ümit yaprak yıldırım yonca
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

    ada altay aras arzu ata aziz başar berrak buket candan ceylan cumhur çağrı çınar
    devrim dicle doğa doğuş döndü duran dursun ekin ergin esen evren evrim fazilet
    ferdi fidan galip gaye gönül güneş hacı halim hasret hazar ırmak ışık ilke inan
    inci iskender kardelen kıvılcım kıymet mazlum mercan meriç miraç müjde nimet olgun
    ömür öner özen özgül özgün poyraz rüya rüzgar seçkin servet simge şafak şeref
    şirin talip tufan tugay tuğra tuna tunç ulaş uygar ülkü yaprak yıldırım yonca
    """
)

#: Names that turn into another everyday word when typed without Turkish
#: letters ("Aslı" -> "asli", essential; "Ilgın" -> "ilgin", your interest).
#: Typed that way they need a surname or a title too.
ASCII_AMBIGUOUS_NAMES = _words("aslı ılgın ogün")

#: Words that often follow an ambiguous name used as a common word ("Çağrı
#: Merkezi", "Güneş Enerjisi"). They do not count as its surname.
NOT_SURNAMES = _words(
    """
    ağacı bilimi burnu çağı çeki dalgası denizi dergisi enerjisi felsefesi fiyatı
    gazetesi gölü günü haritası hattı hızı ittifakı kandili kargo kartı kaydı kaza
    kebabı kebap merkezi nehri numarası paketi paneli parsel saati santrali sayısı
    sigortası sistemi sporları tanrısı tarihi teorisi tutulması türbini vakti yılı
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

#: Words that are not names even after ``ben``, ``adım`` or ``Ad Soyad:``.
NOT_NAMES = _words(
    """
    alman amerikalı arap atatürkçü azeri ermeni fenerbahçe fenerbahçeli fransız
    galatasaray galatasaraylı hristiyan ingiliz italyan japon kürt müslüman
    osmanlı rum rus türk türkmen yahudi yunan
    almanca arapça azerice bulgarca farsça fransızca ingilizce ispanyolca italyanca
    japonca kürtçe rusça türkçe yunanca
    allah avrupalı bilinmiyor belirtilmemiş boş gizli girilmemiş hayır evet yok yoktur
    zorunlu zorunludur anonim misafir test ad adı soyad soyadı isim ismi soyisim soyismi

    bilgi işlem insan kaynakları müşteri hizmetleri destek ekip ekibi birimi departmanı
    ofisi yönetim yönetimi satış pazarlama muhasebe personel öğrenci işleri servisi
    """
)

#: Words that end the value of a form field written in lowercase
#: ("ad soyad: ahmet yılmaz tel: ...").
FIELD_WORDS = _words(
    """
    tc tckn kimlik tel telefon gsm cep mail eposta mesaj adres doğum tarih tarihi
    öğrenci numara numarası no iban bölüm fakülte sınıf yaş cinsiyet şehir il ilçe
    """
)

#: Common Turkish surnames. A capitalised word that is not a known given name
#: still counts as one before a word from this list ("Tuvana Korkmaz").
#: Surnames that are very common words ("Güzel", "Büyük", "Doğru") or places are
#: left out.
SURNAMES = _words(
    """
    acar açıkgöz akbaş akdoğan akın akkaya akkuş aksoy aksu aktaş aktürk akyol
    alagöz alkan altan altınsoy altun aras arıkan arslan aslan ataş avcı avşar
    aydemir aydın babat balcı balkaya baran batur bayraktar bektaş beştaş bilgin
    bilici bolat bostancı bozan bozkurt bulut canpolat cengiz ceylan coşkun
    çağlar çakır çakmaz çelebi çelik çetin çetinkaya çiftçi çolak demir demiralay
    demircan demirci demirel dereli doğan dönmez durmaz durmuş dursun dündar ediş
    eker ekici ekinci encu eraslan erdem erdoğan erkan erkmen eroğlu erol ertaş
    fidan gökçe gökmen gültekin güngör gürbüz gürdal ilhan kandemir kaplan kara
    karabulut karaca karaçöl karadağ karadaş karagöz karahasan karakaş karakaya
    karakoç karakuş karataş karayiğit kardaş kaya kazdal keleş kılıç kılınç
    kızılboğa kızıltaş koç koçak korkmaz koyuncu köksal kurt memiş meral meriç
    morkoç oğuz öcal öksüz ökten ölmez özbek özcan özçelik özdemir özer özkan özmen
    öztürk polat sarıkaya sevim sezgin sönmez subaşı şahan şahin şanverdi şen
    şentürk şimşek tarhan taşdemir tekin tosun tunç turan türkmenoğlu türüt uçar
    uslu ustabaş uysal ünal ünüvar üstünsoy vargün varol vural yalçın yaman yavuz
    yerlikaya yeşilyurt yıldırım yıldız yılmaz yiğit yücel yüksel zeyrek
    """
)

#: Capitalised words that are often followed by a surname but are not a given
#: name: sentence openers and roles ("Başbakan Yılmaz", "Dün Korkmaz geldi").
NOT_BEFORE_SURNAME = _words(
    """
    acaba aferin ah ama ancak artık asıl ayrıca aynı bana bazen bazı belki ben bence benim bile bir biz bizim bu
    bugün bunun burada burası bütün çok çünkü daha dedi demek dün eğer elbette en eski evet ey fakat gerçek gerçekten
    geçen gene hangi hani hâlâ hâlbuki hatta haydi hem hemen hep her herkes hey hiç hiçbir için ile ilk ise işte kim
    kimse lakin meğer merhaba mesela nasıl ne neden nerede neyse niye o ona onlar onun orada oysa önce ötesi peki sana
    sanki selam sen senin sizin siz son sonra sonunda şimdi şu şöyle tabii tam teşekkürler tüm üstelik ve veya ya yani
    yarın yeni yine yoksa zaten yalnız sadece hakeza özellikle nitekim ses

    adım ismim soyadım

    büyük küçük güzel eski uzun kısa genç yaşlı koca doğru temiz yeşil sarı gri mor ağır hafif sıcak soğuk ilahi
    ana anne baba dede nine teyze amca dayı hala kardeş çocuk kadın adam bey genel milli ulusal siyah beyaz kırmızı
    mavi altın kuzey güney doğu batı orta alt üst iç dış yüksek alçak uluslararası paslanmaz kutup kuyruklu

    albay amiral bakan bakanı bakanımız başbakan başkan başkanı başkomutan belediye binbaşı büyükelçi cumhurbaşkanı
    danışman devlet eğitmen gazeteci general hakem hâkim hasta kaleci kaptan komutan milletvekili misafir müfettiş
    müftü müftüsü müşteri oyuncu öğrenci personel polis rehber sanatçı sanık savcı sekreter sekreteri senatör sunucu
    başkanvekili başsavcı başsavcısı direktör direktörü doktoru konsolos kulüp müdürü pilot
    sekreterliği üyesi yardımcısı
    şair şarkıcı tanık teğmen üsteğmen vali valisi veli yazar yarbay yönetici yönetmen yüzbaşı
    """
)

#: Company words. "Ereğli Demir Çelik Sanayi" is not a person.
COMPANY_WORDS = _words(
    """
    ajansı aş ayakkabı fabrikası fabrikaları gıda grubu inşaat kağıt lojistik market mobilya otel oteli petrol
    pastanesi restoran sanayi sanayii spor tekstil ticaret turizm yayınevi yayınları
    """
)
