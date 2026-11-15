




# kasutaja sisestab

# print('Teretulemast kasutama MTÜ Tartu Üliõpilasmaja broneeringusüsteemi!')
# vaata_või_broneeri = input('trüki 1, kui soovid varasemalt tehtud proneeringuid vaadata; trüki 2, kui soovid ise broneeringut teha')








ruum_number_1 = 'ruum_number_1.txt'
ruum_number_2 = 'ruum_number_2.txt'
ruum_number_3 = 'ruum_number_3.txt'


# funktsioonid (siia võiks kirjutada kõik programmis vajalikud funktsioonid): 


def kirjuta_järjendist_faili(faili_nimi, järjend_kirjutamiseks):
    with open(faili_nimi, 'w', encoding='UTF-8') as fail:
        for rida in järjend_kirjutamiseks:
            fail.write(';'.join(str(väärtus) for väärtus in rida) + '\n')


def sorteeri_broneeringud(järjend):
    järjend.sort(
        key=lambda rida: (
            tuple(int(osa) for osa in rida[0].split('-')),
            int(rida[1])
        )
    )


def loe_failist_järjendisse(faili_nimi):
    broneeringud = []

    with open(faili_nimi, 'r', encoding='UTF-8') as fail:
        for rida in fail:
            rida = rida.rstrip('\r\n')
            if rida:
                broneeringud.append(rida.split(';'))

    sorteeri_broneeringud(broneeringud)
    kirjuta_järjendist_faili(faili_nimi, broneeringud)

    return broneeringud


# põhiprogramm:

# pakun välja nii, et iga ruumi jaoks on oma txt fail

# valiku 1 puhul küsib kasutajalt mis ruumi brineeringud teda huvitavad,
# seejärel loeb vastava ruumi faili järjendisse (faili lugemisel sorteeritakse andmed kronoloogilises järjestuses)

# seejärel kuvab saadud järjendi põhjal proneeringud kasutajale (praegu veel lihtsalt järjendi kujul, aga selle muudame ära)



# valiku 2 puhul küsitakse esmalt mis ruum teda huvitab 
# seejärel loeb vastava valitud ruumi faili järjendisse
# siis küsitakse kasutajalt kuupäeva ja kella-aega
# peale seda kontrollitakse kas järjendis olevates andmetes leidub sellele ajavahemikule vaba aega
# kui vaba aeg leidub siis küsitakse muud andmed
# seejärel lisatakse need andmed olemasolevasse järjendisse
# sorteeritakse järjend kronoloogilised järjekorras (ka faili lugemisel sorteeritakse iga kord kronoloogilises järjekorras)  
# kirjutatakse ajalises järjekorras uuesti faili
# jätkatakse algusest kuni klient soovib lõpetada ja valib number 3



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
                sorteeri_broneeringud(ruum_nr_1_järjend)
                kirjuta_järjendist_faili(ruum_number_1, ruum_nr_1_järjend)
                print('Aeg broneeritud')
                break

        if ruum_broneerimiseks == '2':
                    ruum_nr_2_järjend = loe_failist_järjendisse(ruum_number_2)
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
                            for broneering in ruum_nr_2_järjend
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
                        ruum_nr_2_järjend.append(broneering)
                        sorteeri_broneeringud(ruum_nr_2_järjend)
                        kirjuta_järjendist_faili(ruum_number_2, ruum_nr_2_järjend)
                        print('Aeg broneeritud')
                        break

        if ruum_broneerimiseks == '3':
                            ruum_nr_3_järjend = loe_failist_järjendisse(ruum_number_3)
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
                                    for broneering in ruum_nr_3_järjend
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
                                ruum_nr_3_järjend.append(broneering)
                                sorteeri_broneeringud(ruum_nr_3_järjend)
                                kirjuta_järjendist_faili(ruum_number_3, ruum_nr_3_järjend)
                                print('Aeg broneeritud')
                                break
                  
    elif vaata_või_broneeri == '3':
        break


     




