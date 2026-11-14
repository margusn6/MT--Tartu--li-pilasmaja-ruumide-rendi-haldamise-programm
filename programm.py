




# kasutaja sisestab

# print('Teretulemast kasutama MTÜ Tartu Üliõpilasmaja broneeringusüsteemi!')
# vaata_või_broneeri = input('trüki 1, kui soovid varasemalt tehtud proneeringuid vaadata; trüki 2, kui soovid ise broneeringut teha')








import csv

ruum_number_1 = 'ruum_number_1.txt'
ruum_number_2 = 'ruum_number_2.txt'
ruum_number_3 = 'ruum_number_2.txt'


# funktsioonid
# kirjutaja:

def kirjuta_järjendist_faili(faili_nimi, järjend_kirjutamiseks):
    with open(faili_nimi, 'w', newline='', encoding='UTF-8') as fail:
        kirjutaja = csv.writer(fail, delimiter=';')
        kirjutaja.writerows(järjend_kirjutamiseks)


def loe_failist_järjendisse(faili_nimi):
    broneeringud = []

    with open(faili_nimi, 'r', encoding='UTF-8') as fail:
        lugeja = csv.reader(fail, delimiter=';')

        for rida in lugeja:
            if rida:
                broneeringud.append(rida)

    return broneeringud





# põhiprogramm

# tahaks teha nii, et iga ruumi jaoks on oma csv fail

# valiku 1 puhul küsib kasutajalt mis ruumi brineeringud teda huvitavad,
# seejärel loeb vastava ruumi faili järjendisse

# seejärel kuvab saadud järjendi põhjal proneeringud kasutajale



# valiku 2 puhul küsitakse esmalt mis ruum teda huvitab 
# seejärel loeb vastava valitud ruumi faili järjendisse
# siis küsitakse kasutajalt kuupäeva ja kella-aega
# peale seda kontrollitakse kas järjendis olevates andmetes leidub sellele ajavahemikule vaba aega
# kui vaba aeg leidub siis küsitakse muud andmed
# seejärel lisatakse need andmed olemasolevasse järjendisse
# sorteeritakse järjend kronoloogilised järjekorras  
# kirjutatakse ajalises järjekorras uuesti faili
# vastavalt



näidisjärjend = [['2026-11-16', '15', '19', 'Laulukoor Mesipuu', 'Jah'], ['2026-11-16', '18', '21', 'Tansurühm Tuljak', 'Ei']]

while True:
    print('Teretulemast kasutama MTÜ Tartu Üliõpilasmaja broneeringusüsteemi!')
    vaata_või_broneeri = input('trüki 1, kui soovid varasemalt tehtud proneeringuid vaadata; trüki 2, kui soovid ise broneeringut teha; 3 kui soovid lõpetada (siia saab lisada veel funktsionaalsusi)')
    if vaata_või_broneeri == '1':
        ruum_kuvamiseks = input('Sisesta ruumi number mille broneeringuid soovid näha (kas 1; 2 või 3): ')
        if ruum_kuvamiseks == '1':
            print(loe_failist_järjendisse(ruum_number_1))
        elif ruum_kuvamiseks == '2':
            print(loe_failist_järjendisse(ruum_number_2))
        elif ruum_kuvamiseks == '3':
            print(loe_failist_järjendisse(ruum_number_3))
    elif vaata_või_broneeri == '2':
        ruum_broneerimiseks = input('Sisesta ruum mida soovid broneerida (kas 1; 2 või 3)')
        if ruum_broneerimiseks == '1':
            ruum_nr_1_järjend = loe_failist_järjendisse(ruum_number_1)
            while True:
                sisestatud_aasta = input('Sisesta aasta: ')
                sisestatud_kuu = input('Sisesta kuu: ')
                sisestatud_päev = input('Sisesta päev: ')
                sisestatud_kuupäev = sisestatud_aasta + '-' + sisestatud_kuu + '-' + sisestatud_päev
                sisestatud_algus_kellaeg = input('Sisesta alguse kella-aeg (täistund): ')
                sisestatud_lõpp_kellaeg = input('Sisesta ruumide vabastamise kella-aeg (täistund): ')
                try:
                    algus_tund = int(sisestatud_algus_kellaeg)
                    lõpp_tund = int(sisestatud_lõpp_kellaeg)
                except ValueError:
                    print('Sisesta kellaajad täistundidena, näiteks 9 ja 17.')
                    continue

                if not 0 <= algus_tund < lõpp_tund <= 24:
                    print('Lõpuaeg peab olema algusajast hilisem ja kellaajad vahemikus 0 kuni 24.')
                    continue

                aeg_kattub = any(
                    sisestatud_kuupäev == broneering[0]
                    and algus_tund < int(broneering[2])
                    and lõpp_tund > int(broneering[1])
                    for broneering in ruum_nr_1_järjend
                )
                if aeg_kattub:
                    print('Sellel ajal on ruum juba broneeritud')
                    continue

                sisestatud_kollektiiv_nimi = input('Sisesta oma nimi või kollektiivi nimi: ')
                sisestatud_soodustuse_tõend = input('Kas soodustus on? (vasta kas jah või ei): ')
                broneering = [
                    sisestatud_kuupäev,
                    sisestatud_algus_kellaeg,
                    sisestatud_lõpp_kellaeg,
                    sisestatud_kollektiiv_nimi,
                    sisestatud_soodustuse_tõend
                ]
                ruum_nr_1_järjend.append(broneering)
                ruum_nr_1_järjend.sort(key=lambda rida: (rida[0], int(rida[1])))
                kirjuta_järjendist_faili(ruum_number_1, ruum_nr_1_järjend)
                print('Aeg broneeritud')
                break
    elif vaata_või_broneeri == '3':
        break


     




