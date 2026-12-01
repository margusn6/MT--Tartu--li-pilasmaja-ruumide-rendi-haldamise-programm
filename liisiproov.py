# MTÜ Tartu Üliõpilasmaja ruumide rendi haldamise programm
# Tkinteri graafiline liides. Käivita see fail.
# Autorid: Diana Dreving, Margus Niilo, Liisi Valdvee
#
# Programm võimaldab:
#   - lisada broneeringuid (ka korduvalt mitmeks nädalaks järjest),
#   - kontrollida lahtiolekuaegu ja topeltbroneeringuid,
#   - arvutada hinna koos koostööpartneri soodustusega,
#   - kustutada broneeringuid (ka mitu korraga),
#   - vaadata kuu kokkuvõtet ruumide kaupa.
# Andmed hoitakse tekstifailis, et need säiliksid ka pärast programmi sulgemist.

import tkinter as tk                                  # graafiline liides: aken, sildid, nupud
from tkinter import ttk, messagebox, simpledialog     # tabel ja rippmenüü, teateaknad, sisestusaken
from datetime import date, timedelta                  # kuupäevad ja nädalate liitmine


# ---------- KONSTANDID ----------
# Suurte tähtedega muutujad on konstandid: neid programmi töö ajal ei muudeta.
# Kui hind või lahtiolekuaeg muutub, piisab muudatusest ainult siin.

FAIL = "broneeringud.txt"   # fail, kus kõik broneeringud on

# Ruumide tunnihinnad eurodes (sõnastik: võti on ruumi nimi, väärtus tunnihind)
HINNAD = {"Saal": 40, "Väike saal": 25, "Seminariruum": 15}

# Rentija tüübi soodustus (sõnastik): 0.3 tähendab 30%, 0.0 tähendab, et soodustust pole
SOODUSTUSED = {"koostööpartner": 0.3, "tavaline": 0.0}

URITUSE_TYYBID = ["tavaline", "pidu"]   # ürituse tüüp määrab, kui kaua üritus kesta tohib

# Lahtiolekuajad: tavaline üritus kella 8-23, pidu kuni kella 2-ni öösel
LAHTI_ALGUS = 8      # varaseim algusaeg
TAVALINE_LOPP = 23   # tavalise ürituse hiliseim lõpp
PIDU_LOPP = 2        # peo hiliseim lõpp (öösel, järgmisel päeval)

# Rippmenüü kellaajad (täistunnid sõnedena, sest rippmenüü näitab teksti)
ALGUSAJAD = []                                   # alguse valikud
for tund in range(LAHTI_ALGUS, 24):              # tunnid 8, 9, ..., 23
    ALGUSAJAD.append(str(tund))                  # lisame tunni sõnena, nt "8"
LOPUAJAD = []                                    # lõpu valikud
# Kõigepealt päevased tunnid 9-23, siis öised tunnid 0-2 (peo jaoks)
for tund in list(range(LAHTI_ALGUS + 1, 24)) + list(range(0, PIDU_LOPP + 1)):
    LOPUAJAD.append(str(tund))                   # lisame tunni sõnena

# Ühe broneeringu väljad failis (selles järjekorras):
# kuupäev;ruum;algus;lõpp;rentija;rentija_tüüp;ürituse_tüüp
# Näide: 2026-12-15;Saal;18;23;Tudengiselts;tavaline;pidu
# Programmis on üks broneering järjend, nt b[0] on kuupäev ja b[1] ruum.
# Kõik broneeringud koos on kahemõõtmeline järjend (järjend järjenditest).


# ---------- FAILIGA TÖÖ ----------

# Sorteerimise võti: kõigepealt kuupäev, siis alguskellaaeg.
# Kellaaeg tehakse arvuks, et "9" ei satuks "18" järele.
def sorteerimise_võti(rida):
    return (rida[0], int(rida[2]))   # rida[0] on kuupäev, rida[2] on algus


# Loeb broneeringud failist kahemõõtmelisse järjendisse
def loe_failist(faili_nimi):
    broneeringud = []                                  # alguses tühi järjend
    try:                                               # proovime faili avada
        with open(faili_nimi, encoding="UTF-8") as fail:   # with sulgeb faili ise
            for rida in fail:                          # loeme faili rea kaupa
                rida = rida.strip()                    # eemaldame reavahetuse ja tühikud
                if rida != "":                         # tühjad read jätame vahele
                    broneeringud.append(rida.split(";"))   # jagame semikooloni kohalt väljadeks
    except FileNotFoundError:                          # kui faili pole olemas
        pass                                           # esimesel käivitamisel alustame tühja järjendiga
    broneeringud.sort(key=sorteerimise_võti)           # sorteerime kuupäeva ja kellaaja järgi
    return broneeringud                                # tagastame järjendi


# Kirjutab kõik broneeringud faili tagasi
def kirjuta_faili(faili_nimi, broneeringud):
    with open(faili_nimi, "w", encoding="UTF-8") as fail:   # "w" kirjutab faili üle
        for rida in broneeringud:                           # iga broneering eraldi reale
            fail.write(";".join(rida) + "\n")               # väljad semikooloniga kokku, lõppu reavahetus


# ---------- ARVUTUSED JA KONTROLLID ----------

# Lõpuaeg arvuna. Kui üritus läheb üle kesköö, liidame lõpule 24.
# Näide: 20-2 -> lõpp on 2 + 24 = 26
def lopp_arvuna(algus, lopp):
    if lopp <= algus:      # lõpp on "väiksem" kui algus ainult siis, kui minnakse üle kesköö
        return lopp + 24   # lisame ööpäeva
    return lopp            # muidu jääb lõpp samaks


# Hind = tunnihind * kestus * (1 - soodustus)
# Näide: Saal 3 tundi koostööpartnerile = 40 * 3 * 0.7 = 84 €
def arvuta_hind(ruum, algus, lopp, rentija_tyyp):
    kestus = lopp_arvuna(algus, lopp) - algus                                  # kestus tundides
    return round(HINNAD[ruum] * kestus * (1 - SOODUSTUSED[rentija_tyyp]), 2)  # ümardame sentideni


# Kontrollib, kas aeg jääb lahtiolekuaegadesse. Tagastab True või False.
def kas_lubatud_aeg(algus, lopp, urituse_tyyp):
    lopp = lopp_arvuna(algus, lopp)        # üle kesköö mineva aja lõpp, nt 2 -> 26
    if algus < LAHTI_ALGUS:                # enne kella 8 ei saa ühtegi üritust alustada
        return False
    if urituse_tyyp == "pidu":             # pidu võib kesta kuni kella 2-ni öösel
        return lopp <= 24 + PIDU_LOPP      # ehk lõpp kuni 26
    return lopp <= TAVALINE_LOPP           # tavaline üritus peab lõppema hiljemalt kell 23


# Kontrollib, kas uus aeg kattub samas ruumis samal päeval olemasolevaga.
# Kaks aega kattuvad, kui kumbki algab enne teise lõppu.
# Näide: olemas 18-21, uus 20-23 -> 20 < 21 ja 18 < 23, seega kattub.
def kattub(broneeringud, kuupaev, ruum, algus, lopp):
    lopp = lopp_arvuna(algus, lopp)                         # uue aja lõpp arvuna
    for b in broneeringud:                                  # käime kõik broneeringud läbi
        if b[0] == kuupaev and b[1] == ruum:                # võrdleme ainult sama päeva ja ruumiga
            vana_algus = int(b[2])                          # failist loetud väärtus on sõne, teeme arvuks
            vana_lopp = lopp_arvuna(vana_algus, int(b[3]))  # olemasoleva aja lõpp arvuna
            if algus < vana_lopp and vana_algus < lopp:     # kumbki algab enne teise lõppu
                return True                                 # leidsime kattuva broneeringu
    return False                                            # ükski broneering ei kattunud


# Lisab broneeringu igaks nädalaks. Hõivatud kuupäevad jäetakse vahele.
# Tagastab kaks järjendit: lisatud ja hõivatud kuupäevad.
def lisa_broneeringud(broneeringud, kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, uritus, nadalaid):
    lisatud = []                                         # kuupäevad, mis said lisatud
    hoivatud = []                                        # kuupäevad, mis olid juba hõivatud
    esimene = date.fromisoformat(kuupaev)                # sõne "2026-12-01" -> kuupäevaobjekt
    for i in range(nadalaid):                            # i = 0, 1, 2, ...
        kp = (esimene + timedelta(weeks=i)).isoformat()  # sama nädalapäev i nädala pärast, tagasi sõneks
        if kattub(broneeringud, kp, ruum, algus, lopp):  # kui aeg on juba võetud
            hoivatud.append(kp)                          # jätame selle kuupäeva vahele
        else:                                            # kui aeg on vaba
            # failis hoitakse kõike tekstina, seega kellaajad teisendame sõneks
            broneeringud.append([kp, ruum, str(algus), str(lopp), rentija, rentija_tyyp, uritus])
            lisatud.append(kp)                           # jätame meelde, et see kuupäev lisati
    broneeringud.sort(key=sorteerimise_võti)             # uued read õigesse kohta
    return lisatud, hoivatud                             # tagastame mõlemad järjendid


# ---------- NUPPUDE FUNKTSIOONID ----------
# Need funktsioonid käivituvad nupuvajutusel: loevad vormi väljad ja näitavad tulemust.

broneeringud = loe_failist(FAIL)   # loeme broneeringud failist programmi käivitamisel


# Täidab tabeli uuesti. Rea ID on broneeringu järjekorranumber järjendis.
def uuenda_tabel():
    for rida in tabel.get_children():   # get_children() annab kõigi tabeliridade ID-d
        tabel.delete(rida)              # tühjendame tabeli, et read ei tuleks topelt
    for i in range(len(broneeringud)):  # i on broneeringu järjekorranumber
        # järjendi lahtipakkimine: iga väli eraldi muutujasse
        kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, uritus = broneeringud[i]
        hind = arvuta_hind(ruum, int(algus), int(lopp), rentija_tyyp)   # hind arvutatakse iga kord uuesti
        # "" tähendab, et rida on ülemisel tasemel, "end" lisab selle tabeli lõppu
        tabel.insert("", "end", iid=str(i),
                     values=(kuupaev, ruum, algus + "-" + lopp, rentija, rentija_tyyp, uritus, hind))


# Käivitub nupust "Lisa broneering": loeb vormi, kontrollib ja lisab broneeringu(d)
def lisa():
    kuupaev = kuupaev_vali.get().strip()   # get() annab välja sisu sõnena, strip() eemaldab tühikud
    ruum = ruum_vali.get()                 # valitud ruum
    algus = algus_vali.get()               # valitud algustund, nt "18"
    lopp = lopp_vali.get()                 # valitud lõputund
    rentija = rentija_vali.get().strip()   # rentija nimi
    rentija_tyyp = rentija_tyyp_vali.get() # koostööpartner või tavaline
    uritus = uritus_vali.get()             # tavaline või pidu

    # Kõik väljad peavad olema täidetud
    if "" in (kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, uritus):
        messagebox.showerror("Viga", "Täida kõik väljad.")   # teateaken veaga
        return                                              # lõpetame, midagi ei lisata
    if ";" in rentija:                                      # semikoolon rikuks faili ülesehituse
        messagebox.showerror("Viga", "Nimi ei tohi sisaldada semikoolonit.")
        return

    try:                                        # proovime kuupäeva ja nädalate arvu kontrollida
        date.fromisoformat(kuupaev)             # annab vea, kui kuupäev on vale, nt 2026-02-30
        nadalaid = int(nadalad_vali.get())      # annab vea, kui pole täisarv
    except ValueError:                          # kui tekkis viga
        messagebox.showerror("Viga", "Kuupäev peab olema kujul AAAA-KK-PP ja nädalate arv täisarv.")
        return

    algus = int(algus)   # tund sõnest arvuks
    lopp = int(lopp)     # tund sõnest arvuks
    if not kas_lubatud_aeg(algus, lopp, uritus):   # lahtiolekuaegade kontroll
        messagebox.showerror("Viga", "Tavaline üritus kella 8-23, pidu kella 8-st kuni kella 2-ni öösel.")
        return

    # Proovime lisada (ka korduvalt mitmeks nädalaks)
    lisatud, hoivatud = lisa_broneeringud(broneeringud, kuupaev, ruum, algus, lopp,
                                          rentija, rentija_tyyp, uritus, nadalaid)
    if not lisatud:                                                  # tühi järjend: midagi ei lisatud
        messagebox.showwarning("Hõivatud", "Valitud aeg on juba hõivatud.")
        return

    kirjuta_faili(FAIL, broneeringud)   # salvestame muudatuse faili
    uuenda_tabel()                      # näitame uut seisu tabelis
    # Paneme kasutajale teate kokku
    teade = ("Lisatud " + str(len(lisatud)) + " broneeringut, hind igaühe eest "
             + str(arvuta_hind(ruum, algus, lopp, rentija_tyyp)) + " €.")
    if hoivatud:                                              # kui mõni kuupäev oli juba võetud
        teade += "\n\nJuba hõivatud:\n" + "\n".join(hoivatud)  # lisame need teate lõppu
    messagebox.showinfo("Lisatud", teade)                     # näitame teadet


# Kustutab tabelis valitud broneeringud. Mitu rida saab valida Ctrl või Shift klahviga.
def kustuta():
    valitud = tabel.selection()      # valitud ridade ID-d
    if not valitud:                  # ühtegi rida pole valitud
        messagebox.showinfo("Kustuta", "Vali kõigepealt tabelist broneering.")
        return
    # Küsime nõusolekut. Kui kasutaja vastab "Ei", lõpetame.
    if not messagebox.askyesno("Kinnitus", "Kas soovid kustutada " + str(len(valitud)) + " broneeringut?"):
        return
    # Rea ID on järjekorranumber järjendis. Kustutame lõpust alates,
    # et eespool olevate ridade numbrid ei muutuks.
    numbrid = []                     # valitud ridade numbrid
    for rea_id in valitud:           # käime valitud read läbi
        numbrid.append(int(rea_id))  # ID on sõne, teeme arvuks
    numbrid.sort(reverse=True)       # suurimast väiksemani
    for nr in numbrid:               # kustutame lõpust alates
        broneeringud.pop(nr)         # pop() eemaldab järjendist selle kohaga elemendi
    kirjuta_faili(FAIL, broneeringud)   # muudatus ka faili
    uuenda_tabel()                      # ja tabelisse


# Näitab valitud kuu kokkuvõtet ruumide kaupa
def naita_kuu_kokkuvotet():
    # Avab väikese akna, kuhu kasutaja kirjutab kuu
    kuu = simpledialog.askstring("Kuu kokkuvõte", "Sisesta kuu kujul AAAA-KK (näiteks 2026-12):")
    if not kuu:                       # kasutaja vajutas "Cancel" või jättis välja tühjaks
        return
    ruumide_kaupa = {}                # sõnastik: ruum -> [broneeringute arv, tulu]
    for ruum in HINNAD:               # sõnastiku läbimisel saame võtmed ehk ruumide nimed
        ruumide_kaupa[ruum] = [0, 0]  # alguses 0 broneeringut ja 0 € tulu
    for b in broneeringud:            # käime kõik broneeringud läbi
        if b[0].startswith(kuu):      # kuupäev algab valitud kuuga, nt "2026-12"
            ruumide_kaupa[b[1]][0] += 1   # b[1] on ruum: suurendame broneeringute arvu
            ruumide_kaupa[b[1]][1] += arvuta_hind(b[1], int(b[2]), int(b[3]), b[5])   # lisame tulu

    teade = "Kuu " + kuu + "\n\n"     # teate algus
    koguarv = 0                       # kõigi ruumide broneeringud kokku
    kogutulu = 0                      # kõigi ruumide tulu kokku
    for ruum in ruumide_kaupa:        # iga ruum eraldi real
        arv, tulu = ruumide_kaupa[ruum]   # [arv, tulu] -> kaks muutujat
        teade += ruum + ": " + str(arv) + " broneeringut, " + str(round(tulu, 2)) + " €\n"
        koguarv += arv                # liidame kogusummale
        kogutulu += tulu
    teade += "\nKOKKU: " + str(koguarv) + " broneeringut, " + str(round(kogutulu, 2)) + " €"
    messagebox.showinfo("Kuu kokkuvõte", teade)   # näitame kokkuvõtet teateaknas


# ---------- AKEN ----------
# grid() paigutab elemendid ridadesse ja veergudesse, pack() paneb need üksteise alla.

aken = tk.Tk()                                          # programmi peaaken
aken.title("MTÜ Tartu Üliõpilasmaja ruumide rent")      # tekst akna ülaservas

# Broneeringute tabel
veerud = ("Kuupäev", "Ruum", "Aeg", "Rentija", "Rentija tüüp", "Üritus", "Hind (€)")   # veergude nimed
tabel = ttk.Treeview(aken, columns=veerud, show="headings", height=12)   # show="headings" peidab tühja esimese veeru
for veerg in veerud:                       # iga veeru jaoks
    tabel.heading(veerg, text=veerg)       # veeru pealkiri
    tabel.column(veerg, width=130)         # veeru laius pikslites
tabel.grid(row=0, column=0, columnspan=2, padx=10, pady=10)   # tabel akna ülaossa, üle 2 veeru

# Sisestusvorm tabeli all vasakul. Frame on konteiner, mis hoiab vormi välju koos.
vorm = tk.Frame(aken)
vorm.grid(row=1, column=0, sticky="w", padx=10)   # sticky="w" ehk vasakule servale

# Vormi väljad. Rippmenüüd (readonly) lubavad valida ainult etteantud väärtuste seast.
kuupaev_vali = tk.Entry(vorm)                                    # tekstiväli kuupäevale
kuupaev_vali.insert(0, date.today().isoformat())                 # vaikimisi tänane kuupäev
ruum_vali = ttk.Combobox(vorm, values=list(HINNAD), state="readonly")            # ruumide nimed sõnastikust
algus_vali = ttk.Combobox(vorm, values=ALGUSAJAD, state="readonly", width=5)     # algustunnid
lopp_vali = ttk.Combobox(vorm, values=LOPUAJAD, state="readonly", width=5)       # lõputunnid
rentija_vali = tk.Entry(vorm)                                                    # vaba tekstiväli nimele
rentija_tyyp_vali = ttk.Combobox(vorm, values=list(SOODUSTUSED), state="readonly")   # rentija tüübid
uritus_vali = ttk.Combobox(vorm, values=URITUSE_TYYBID, state="readonly")        # ürituse tüübid
nadalad_vali = tk.Spinbox(vorm, from_=1, to=52, width=5)                         # noolenuppudega arv 1-52

# Iga välja silt ja väli paarina, et neid saaks tsükliga paigutada
valjad = [("Kuupäev (AAAA-KK-PP)", kuupaev_vali), ("Ruum", ruum_vali), ("Algus (tund)", algus_vali),
          ("Lõpp (tund)", lopp_vali), ("Rentija", rentija_vali), ("Rentija tüüp", rentija_tyyp_vali),
          ("Ürituse tüüp", uritus_vali), ("Mitu nädalat", nadalad_vali)]
for nr in range(len(valjad)):                                            # nr on vormi rea number
    silt, vali = valjad[nr]                                              # paar kaheks muutujaks
    tk.Label(vorm, text=silt).grid(row=nr, column=0, sticky="e", pady=2) # silt vasakul, paremale joondatud
    vali.grid(row=nr, column=1, sticky="w", pady=2)                      # väli paremal

# Nupud vormi kõrval. command= määrab, milline funktsioon nupuvajutusel käivitub.
# Funktsiooni nime järel pole sulge, sest funktsioon käivitatakse alles nupuvajutusel.
nupud = tk.Frame(aken)                                     # konteiner nuppudele
nupud.grid(row=1, column=1, sticky="n", padx=10)           # sticky="n" ehk ülaserva
tk.Button(nupud, text="Lisa broneering", width=18, command=lisa).pack(pady=3)
tk.Button(nupud, text="Kustuta valitud", width=18, command=kustuta).pack(pady=3)
tk.Label(nupud, text="Mitu rida: Ctrl või Shift + klõps", fg="gray").pack(pady=3)   # vihje kasutajale
tk.Button(nupud, text="Kuu kokkuvõte", width=18, command=naita_kuu_kokkuvotet).pack(pady=3)

uuenda_tabel()    # näitame failist loetud broneeringuid kohe tabelis
aken.mainloop()   # hoiab akna lahti ja ootab kasutaja tegevusi
