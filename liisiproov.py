# MTÜ Tartu Üliõpilasmaja ruumide rendi haldamise programm
# Tkinteri graafiline liides. Käivita see fail.
# Enne esimest käivitamist paigalda kalendri teek: pip install tkcalendar
# Autorid: Diana Dreving, Margus Niilo, Liisi Valdvee
#
# Programm võimaldab:
#   - lisada broneeringuid (ka korduvalt mitmeks nädalaks järjest),
#   - kontrollida lahtiolekuaegu ja topeltbroneeringuid,
#   - arvutada hinna koos koostööpartneri soodustusega,
#   - kustutada broneeringuid,
#   - vaadata kuu kokkuvõtet ruumide kaupa.
# Andmed hoitakse tekstifailis, et need säiliksid ka pärast programmi sulgemist.
#
# Programmi ülesehitus:
#   1. KONSTANDID  – hinnad, soodustused, lahtiolekuajad ja rippmenüüde valikud
#   2. LOOGIKA     – funktsioonid, mis loevad/salvestavad faili ning arvutavad ja kontrollivad
#   3. LIIDES      – funktsioonid, mis käivituvad nupuvajutusel
#   4. AKEN        – akna, tabeli, vormi ja nuppude loomine

import tkinter as tk  # graafiline liides: aken ja nupud
from tkinter import ttk, messagebox, simpledialog  # tabel ja rippmenüü, teateaknad, kuu küsimise aken
from datetime import date, timedelta  # kuupäevad ja nädala liitmine (korduv broneering)
from tkcalendar import DateEntry  # kuupäeva valimine kalendrist (paigalda: pip install tkcalendar)


# ---------- KONSTANDID ----------
# Suurte tähtedega muutujad on konstandid: neid programmi töö ajal ei muudeta.
# Kui hind või lahtiolekuaeg muutub, piisab muudatusest ainult siin.

# Kõik broneeringud on ühes failis
FAIL = "broneeringud.txt"

# Ruumide tunnihinnad eurodes (sõnastik: võti on ruumi nimi, väärtus tunnihind)
HINNAD = {"Saal": 40, "Väike saal": 25, "Seminariruum": 15}

# Rentija tüübi soodustus (sõnastik). Koostööpartner saab 30% soodsamalt.
# 0.3 tähendab 30%, 0.0 tähendab, et soodustust pole.
SOODUSTUSED = {"koostööpartner": 0.3, "tavaline": 0.0}

# Ürituse tüübid. Tüüp määrab, kui kaua üritus kesta tohib.
URITUSE_TYYBID = ["tavaline", "pidu"]

# Lahtiolekuajad: tavaline üritus kella 8-23, pidu kuni kella 2-ni öösel
LAHTI_ALGUS = 8      # varaseim algusaeg
TAVALINE_LOPP = 23   # tavalise ürituse hiliseim lõpp
PIDU_LOPP = 2        # peo hiliseim lõpp (öösel, järgmisel päeval)

# Rippmenüü kellaajad kujul "08:00". Algus kella 8-23, lõpp kella 9-23 ja peol ka 00-02 öösel.
ALGUSAJAD = []
for tund in range(LAHTI_ALGUS, 24):  # tunnid 8, 9, ..., 23
    ALGUSAJAD.append(str(tund).zfill(2) + ":00")  # zfill lisab ette nulli: 8 -> "08"
LOPUAJAD = []
# Kõigepealt päevased tunnid 9-23, siis öised tunnid 0-2 (peo jaoks)
for tund in list(range(LAHTI_ALGUS + 1, 24)) + list(range(0, PIDU_LOPP + 1)):
    LOPUAJAD.append(str(tund).zfill(2) + ":00")

# Ühe broneeringu väljad failis (selles järjekorras):
# kuupäev ; ruum ; algus ; lõpp ; rentija ; rentija_tüüp ; ürituse_tüüp
# Näide: 2026-12-15;Saal;18;23;Tudengiselts;tavaline;pidu
# Programmis on üks broneering järjend, nt b[0] on kuupäev ja b[1] ruum.
# Kõik broneeringud koos on kahemõõtmeline järjend (järjend järjenditest).


# ---------- LOOGIKA ----------
# Need funktsioonid ei sõltu graafilisest liidesest: need arvutavad ja kontrollivad andmeid.

# Sorteerib broneeringud kronoloogiliselt: kõigepealt kuupäev, siis alguskellaaeg.
# Kuupäev jagatakse osadeks ja tehakse arvudeks: "2026-1-5" -> (2026, 1, 5),
# nii sorteeruvad õigesti ka kuupäevad, mille ees pole nulli.
# Kellaaeg tehakse arvuks, et "9" ei satuks "18" järele.
def sorteerimise_võti(rida):
    aasta, kuu, päev = rida[0].split('-')
    return (int(aasta), int(kuu), int(päev), int(rida[2]))

def sorteeri_broneeringud(järjend):
    järjend.sort(key=sorteerimise_võti)


# Kirjutab järjendi faili tagasi: iga broneering eraldi reale, väljad semikooloniga.
# with sulgeb faili ise, ka siis, kui tekib viga.
def kirjuta_järjendist_faili(faili_nimi, järjend_kirjutamiseks):
    with open(faili_nimi, 'w', encoding='UTF-8') as fail:
        for rida in järjend_kirjutamiseks:
            fail.write(';'.join(rida) + '\n')


# Loeb broneeringud failist kahemõõtmelisse järjendisse ja sorteerib need.
def loe_failist_järjendisse(faili_nimi):
    broneeringud = []
    try:
        with open(faili_nimi, 'r', encoding='UTF-8') as fail:
            for rida in fail:
                rida = rida.strip()      # eemaldame reavahetuse ja tühikud
                if rida != "":           # tühjad read jätame vahele
                    broneeringud.append(rida.split(';'))
    except FileNotFoundError:
        # Esimesel käivitamisel faili veel pole, alustame tühja järjendiga
        return broneeringud
    sorteeri_broneeringud(broneeringud)
    return broneeringud


# Kestus tundides. Pidu võib minna üle kesköö, siis liidame 24
# Näide: 20-2 -> lõpp 2 + 24 = 26, kestus 26 - 20 = 6 tundi
def kestus(algus, lopp):
    if lopp <= algus:  # lõpp on "väiksem" kui algus ainult siis, kui minnakse üle kesköö
        lopp = lopp + 24
    return lopp - algus


# Hind = tunnihind * kestus, millest arvatakse maha soodustus
# Näide: Saal 3 tundi koostööpartnerile = 40 * 3 * (1 - 0.3) = 84 €
def arvuta_hind(ruum, algus, lopp, rentija_tyyp):
    hind = HINNAD[ruum] * kestus(algus, lopp)  # täishind
    soodustus = SOODUSTUSED[rentija_tyyp]      # nt 0.3
    hind = hind * (1 - soodustus)              # 30% soodustuse korral maksab 70%
    return round(hind, 2)                      # ümardame sentideni


# Kontrollib, kas aeg jääb lahtiolekuaegadesse.
# Tagastab True, kui aeg on lubatud, ja False, kui ei ole.
def kas_lubatud_aeg(algus, lopp, urituse_tyyp):
    if algus < LAHTI_ALGUS:  # enne kella 8 ei saa ühtegi üritust alustada
        return False
    if urituse_tyyp == "pidu":
        if lopp <= algus:          # läheb üle kesköö
            return lopp <= PIDU_LOPP
        return lopp <= 24          # lõpeb samal päeval
    else:
        # Tavaline üritus: lõpp peab olema pärast algust ja hiljemalt kell 23
        return algus < lopp <= TAVALINE_LOPP


# Kontrollib, kas uus aeg kattub samas ruumis samal päeval olemasolevaga.
# Üle kesköö mineva aja lõpule liidame 24, et ajad oleksid võrreldavad.
# Kaks ajavahemikku kattuvad, kui kumbki algab enne teise lõppu.
# Näide: olemas 18-21, uus 20-23 -> 20 < 21 ja 18 < 23, seega kattub.
def kattub(broneeringud, kuupaev, ruum, algus, lopp):
    uus_lopp = lopp
    if uus_lopp <= algus:
        uus_lopp = uus_lopp + 24
    for b in broneeringud:
        if b[0] == kuupaev and b[1] == ruum:  # võrdleme ainult sama päeva ja sama ruumiga
            vana_algus = int(b[2])  # failist loetud väärtused on sõned, teeme arvuks
            vana_lopp = int(b[3])
            if vana_lopp <= vana_algus:
                vana_lopp = vana_lopp + 24
            if algus < vana_lopp and vana_algus < uus_lopp:
                return True  # leidsime kattuva broneeringu, edasi pole vaja otsida
    return False  # ükski broneering ei kattunud


# Sama nädalapäev mitu nädalat järjest
# Näide: ("2026-12-01", 3) -> ["2026-12-01", "2026-12-08", "2026-12-15"]
def korduvad_kuupaevad(kuupaev, nadalaid):
    algus = date.fromisoformat(kuupaev)  # sõne "2026-12-01" -> kuupäevaobjekt
    kuupaevad = []
    for i in range(nadalaid):  # i = 0, 1, 2, ...
        # Liidame i nädalat ja teeme tulemuse tagasi sõneks
        kuupaevad.append((algus + timedelta(weeks=i)).isoformat())
    return kuupaevad


# Proovib lisada broneeringu(d). Tagastab kaks järjendit: lisatud ja hõivatud kuupäevad.
# Hõivatud kuupäevad jäetakse vahele, ülejäänud lisatakse.
def lisa_broneering(broneeringud, kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, urituse_tyyp, nadalaid):
    lisatud = []
    hoivatud = []
    for kp in korduvad_kuupaevad(kuupaev, nadalaid):  # üks kuupäev iga nädala kohta
        if kattub(broneeringud, kp, ruum, algus, lopp):
            hoivatud.append(kp)
        else:
            # Failis hoitakse kõike tekstina, seega kellaajad teisendame sõneks
            broneeringud.append([kp, ruum, str(algus), str(lopp), rentija, rentija_tyyp, urituse_tyyp])
            lisatud.append(kp)
    if lisatud:  # tühi järjend on väär, seega sorteerime ainult siis, kui midagi lisati
        sorteeri_broneeringud(broneeringud)  # uued read õigesse kohta
    return lisatud, hoivatud


# Tagastab kuu kokkuvõtte: sõnastik ruum -> [arv, tulu] ning kogusummad (kuu kujul "2026-12")
def kuu_kokkuvote(broneeringud, kuu):
    # Alguses on igal ruumil 0 broneeringut ja 0 € tulu
    ruumide_kaupa = {}
    for ruum in HINNAD:  # sõnastiku läbimisel saame võtmed ehk ruumide nimed
        ruumide_kaupa[ruum] = [0, 0]
    koguarv = 0
    kogutulu = 0
    for b in broneeringud:
        if b[0][:7] == kuu:  # kuupäeva 7 esimest märki on aasta ja kuu, nt "2026-12"
            ruum = b[1]
            hind = arvuta_hind(ruum, int(b[2]), int(b[3]), b[5])  # b[5] on rentija tüüp
            ruumide_kaupa[ruum][0] += 1     # ruumi broneeringute arv
            ruumide_kaupa[ruum][1] += hind  # ruumi tulu
            koguarv += 1
            kogutulu += hind
    return ruumide_kaupa, koguarv, round(kogutulu, 2)


# ---------- GRAAFILINE LIIDES ----------
# Need funktsioonid seovad nupud loogikaga: loevad vormi väljad ja näitavad tulemust.

# Loeme broneeringud failist programmi käivitamisel.
# Järjendit kasutavad kõik allolevad funktsioonid.
broneeringud = loe_failist_järjendisse(FAIL)


# Täidab tabeli uuesti kuupäeva järjekorras, koos arvutatud hinnaga
def uuenda_tabel():
    # Kõigepealt tühjendame tabeli, et read ei tuleks topelt.
    # get_children() annab kõigi tabeliridade ID-d.
    for rida in tabel.get_children():
        tabel.delete(rida)
    # Seejärel lisame kõik broneeringud uuesti
    for b in broneeringud:
        kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, uritus = b  # järjendi lahtipakkimine muutujateks
        aeg = algus + "-" + lopp  # tabelis näitame aega kujul "18-23"
        hind = arvuta_hind(ruum, int(algus), int(lopp), rentija_tyyp)
        # "" tähendab, et rida on ülemisel tasemel, "end" lisab selle tabeli lõppu
        tabel.insert("", "end", values=(kuupaev, ruum, aeg, rentija, rentija_tyyp, uritus, hind))


# Käivitub nupust "Lisa broneering": loeb vormi väljad, kontrollib neid ja lisab broneeringu(d)
def lisa():
    # Loeme väljade väärtused. get() annab välja sisu sõnena.
    kuupaev = kuupaev_vali.get().strip()
    ruum = ruum_vali.get()
    rentija = rentija_vali.get().strip()  # strip() eemaldab kogemata sisestatud tühikud
    rentija_tyyp = rentija_tyyp_vali.get()
    uritus = uritus_vali.get()
    algus_tekst = algus_vali.get()  # nt "18:00"
    lopp_tekst = lopp_vali.get()

    # Kõik väljad peavad olema täidetud
    if (kuupaev == "" or ruum == "" or rentija == "" or rentija_tyyp == "" or uritus == ""
            or algus_tekst == "" or lopp_tekst == ""):
        messagebox.showerror("Viga", "Täida kõik väljad.")
        return  # lõpetame funktsiooni, midagi ei lisata

    # Kuupäev peab olema kujul AAAA-KK-PP
    # fromisoformat annab vea (ValueError), kui kuupäev on vales vormis või pole olemas, nt 2026-02-30
    try:
        date.fromisoformat(kuupaev)
    except ValueError:
        messagebox.showerror("Viga", "Kuupäev peab olema kujul AAAA-KK-PP, näiteks 2026-12-15.")
        return

    # Kellaajast võtame tunni: "18:00" -> 18 (kaks esimest märki)
    algus = int(algus_tekst[:2])
    lopp = int(lopp_tekst[:2])

    # Nädalate arv peab olema täisarv (Spinboxi saab ka käsitsi kirjutada)
    try:
        nadalaid = int(nadalad_vali.get())
    except ValueError:
        messagebox.showerror("Viga", "Nädalate arv peab olema täisarv.")
        return

    # Lahtiolekuaegade kontroll
    if not kas_lubatud_aeg(algus, lopp, uritus):
        # Veateade sõltub ürituse tüübist, et kasutaja teaks, mis aeg on lubatud
        if uritus == "pidu":
            messagebox.showerror("Viga", "Pidu saab olla kella 8-st kuni kella 2-ni öösel.")
        else:
            messagebox.showerror("Viga", "Tavalist üritust saab broneerida kella 8-23.")
        return

    # Proovime lisada (ka korduvalt mitmeks nädalaks)
    lisatud, hoivatud = lisa_broneering(
        broneeringud, kuupaev, ruum, algus, lopp, rentija, rentija_tyyp, uritus, nadalaid
    )

    # Kui midagi lisati, salvestame faili, uuendame tabelit ja anname kasutajale teada
    if lisatud:
        kirjuta_järjendist_faili(FAIL, broneeringud)
        uuenda_tabel()
        hind = arvuta_hind(ruum, algus, lopp, rentija_tyyp)  # ühe broneeringu hind
        teade = "Lisatud " + str(len(lisatud)) + " broneeringut, hind igaühe eest " + str(hind) + " €."
        if hoivatud:  # korduva broneeringu korral võisid mõned kuupäevad olla juba hõivatud
            teade = teade + "\n\nJuba hõivatud ja jäid lisamata:\n" + "\n".join(hoivatud)
        messagebox.showinfo("Lisatud", teade)
    else:
        messagebox.showwarning("Hõivatud", "Valitud aeg on juba hõivatud, midagi ei lisatud.")


# Kustutab tabelis valitud broneeringu
def kustuta():
    valitud = tabel.selection()  # valitud rea ID
    if not valitud:  # ühtegi rida pole valitud
        messagebox.showinfo("Kustuta", "Vali kõigepealt tabelist broneering.")
        return
    vaartused = tabel.item(valitud[0])["values"]  # valitud rea väärtused järjendina
    # Tabel võib väärtused teisendada arvuks, seepärast teeme need uuesti sõneks
    kuupaev = str(vaartused[0])
    ruum = str(vaartused[1])
    algus, lopp = str(vaartused[2]).split("-")  # "18-23" -> "18" ja "23"
    # Otsime sobiva broneeringu järjendist ja eemaldame selle.
    # Kuupäev, ruum ja aeg määravad broneeringu üheselt, sest kattuvaid aegu ei lubata.
    for b in broneeringud:
        if b[0] == kuupaev and b[1] == ruum and b[2] == algus and b[3] == lopp:
            broneeringud.remove(b)
            break  # leidsime õige, edasi pole vaja otsida
    kirjuta_järjendist_faili(FAIL, broneeringud)  # muudatus ka faili
    uuenda_tabel()                       # ja tabelisse
    messagebox.showinfo("Kustutatud", "Broneering kustutatud.")


# Näitab valitud kuu kokkuvõtet
def naita_kuu_kokkuvotet():
    # Avab väikese akna, kuhu kasutaja kirjutab kuu
    kuu = simpledialog.askstring("Kuu kokkuvõte", "Sisesta kuu kujul AAAA-KK (näiteks 2026-12):")
    if not kuu:  # kasutaja vajutas "Cancel" või jättis välja tühjaks
        return
    ruumide_kaupa, koguarv, kogutulu = kuu_kokkuvote(broneeringud, kuu)
    # Paneme teate kokku: iga ruum eraldi real, lõpus kogusumma
    teade = "Kuu " + kuu + "\n\n"
    for ruum in ruumide_kaupa:
        arv, tulu = ruumide_kaupa[ruum]  # [arv, tulu] -> kaks muutujat
        teade = teade + ruum + ": " + str(arv) + " broneeringut, " + str(round(tulu, 2)) + " €\n"
    teade = teade + "\nKOKKU: " + str(koguarv) + " broneeringut, " + str(kogutulu) + " €"
    messagebox.showinfo("Kuu kokkuvõte", teade)


# ---------- AKEN ----------
# grid() paigutab elemendid ridadesse ja veergudesse, pack() paneb need üksteise alla.
aken = tk.Tk()  # programmi peaaken
aken.title("MTÜ Tartu Üliõpilasmaja ruumide rent")  # tekst akna ülaservas

# Broneeringute tabel (show="headings" peidab Treeview' tühja esimese veeru)
veerud = ("Kuupäev", "Ruum", "Aeg", "Rentija", "Rentija tüüp", "Üritus", "Hind (€)")
tabel = ttk.Treeview(aken, columns=veerud, show="headings", height=12)  # height = nähtavate ridade arv
for veerg in veerud:
    tabel.heading(veerg, text=veerg)  # veeru pealkiri
    tabel.column(veerg, width=130)    # veeru laius pikslites
tabel.grid(row=0, column=0, columnspan=4, padx=10, pady=10)  # tabel akna ülaossa, üle 4 veeru

# Sisestusvorm tabeli all vasakul. Frame on konteiner, mis hoiab vormi välju koos.
vorm = tk.Frame(aken)
vorm.grid(row=1, column=0, sticky="w", padx=10, pady=5)  # sticky="w" ehk vasakule servale


# Abifunktsioon: paneb vormi ühele reale sildi ja selle kõrvale sisestusvälja
def lisa_rida(silt, vali, nr):
    tk.Label(vorm, text=silt).grid(row=nr, column=0, sticky="e", pady=2)  # silt vasakul, paremale joondatud
    vali.grid(row=nr, column=1, sticky="w", pady=2)                       # väli paremal


# Vormi väljad. Rippmenüüd (readonly) lubavad valida ainult etteantud väärtuste seast.
# Kuupäeva väli, millele klõpsates avaneb kalender. date_pattern määrab kuju AAAA-KK-PP,
# locale näitab kuude ja nädalapäevade nimed eesti keeles.
kuupaev_vali = DateEntry(vorm, date_pattern="yyyy-mm-dd", locale="et_EE", width=12)
ruum_vali = ttk.Combobox(vorm, values=list(HINNAD), state="readonly")  # ruumide nimed sõnastikust
algus_vali = ttk.Combobox(vorm, values=ALGUSAJAD, state="readonly", width=7)
lopp_vali = ttk.Combobox(vorm, values=LOPUAJAD, state="readonly", width=7)
rentija_vali = tk.Entry(vorm)  # vaba tekstiväli rentija nimele
rentija_tyyp_vali = ttk.Combobox(vorm, values=list(SOODUSTUSED), state="readonly")
uritus_vali = ttk.Combobox(vorm, values=URITUSE_TYYBID, state="readonly")
nadalad_vali = tk.Spinbox(vorm, from_=1, to=52, width=5)  # noolenuppudega arv 1-52

# Paigutame väljad vormi ridadele 0-7
lisa_rida("Kuupäev", kuupaev_vali, 0)
lisa_rida("Ruum", ruum_vali, 1)
lisa_rida("Algus", algus_vali, 2)
lisa_rida("Lõpp", lopp_vali, 3)
lisa_rida("Rentija", rentija_vali, 4)
lisa_rida("Rentija tüüp", rentija_tyyp_vali, 5)
lisa_rida("Ürituse tüüp", uritus_vali, 6)
lisa_rida("Mitu nädalat", nadalad_vali, 7)

# Nupud vormi kõrval. command= määrab, milline funktsioon nupuvajutusel käivitub.
# Funktsiooni nime järel pole sulge, sest funktsioon käivitatakse alles nupuvajutusel.
nupud = tk.Frame(aken)
nupud.grid(row=1, column=1, sticky="n", padx=10, pady=5)  # sticky="n" ehk ülaserva

tk.Button(nupud, text="Lisa broneering", width=18, command=lisa).pack(pady=3)
tk.Button(nupud, text="Kustuta valitud", width=18, command=kustuta).pack(pady=3)
tk.Button(nupud, text="Kuu kokkuvõte", width=18, command=naita_kuu_kokkuvotet).pack(pady=3)

uuenda_tabel()   # näitame failist loetud broneeringuid kohe tabelis
aken.mainloop()  # hoiab akna lahti ja ootab kasutaja tegevusi
