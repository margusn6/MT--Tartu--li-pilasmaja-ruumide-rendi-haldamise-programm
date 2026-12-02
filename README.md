# See on projekti README fail

Siia saame siis kirjutada projekti lühitutvustuse ja muud seesugust vastavalt vajadusele.

## MTÜ Tartu Üliõpilasmaja ruumide rendi haldamise programm 

### Autorid: Diana Dreving, Margus Niilo, Liisi Valdvee 

### Teema ja eesmärk 
Teeme MTÜle ruumide rendi haldamise programmi. Valisime selle teema, sest analüüsime Infosüsteemide aines MTÜ Tartu Üliõpilasmaja tegevust ja koostame majale infosüsteemi arengukava. Selles projektis teeme töötava broneerimisprogrammi prototüübi, mis viib osa arengukavast ka päriselt ellu. Eesmärk on teha lihtne programm, mis hoiab broneeringud ja hinnad ühes kohas ning ei luba sama ruumi samale ajale kaks korda broneerida. 

### Programmi kirjeldus 
Programm on Pythonis kirjutatud Tkinteri graafilise liidesega rakendus. Broneeringud hoitakse tekstifailis, kus igal real on üks broneering: kuupäev, ruum, algus- ja lõpuaeg, rentija, rentija tüüp ja ürituse tüüp. Käivitamisel loeb programm failist broneeringud ja näitab neid aknas tabelina. 

Põhivõimalused: 

- Broneeringu lisamine. Kasutaja sisestab kuupäeva, ruumi, kellaajad, rentija, rentija tüübi ja ürituse tüübi. 

- Vaba aja kontroll. Programm ei luba lisada broneeringut, mis kattub samas ruumis olemasolevaga. 

- Lahtiolekuajad. Tavalisi üritusi saab broneerida kella 8–23, pidusid kuni kella 2-ni öösel. 

- Korduv broneering. Sama aja saab lisada mitmeks nädalaks järjest. Programm näitab, millised kuupäevad on juba hõivatud. 

- Hinna arvutamine. Hind sõltub ruumi tunnihinnast, kestusest ja rentija tüübist. Koostööpartnerid saavad soodustust, teised maksavad täishinda. 

- Kuu kokkuvõte. Programm näitab valitud kuu broneeringute arvu ja tulu, ka ruumide kaupa. 

- Salvestamine. Muudatused kirjutatakse faili tagasi. 

Ruumide tunnihinnad ja rentijate soodustused on sõnastikes. Broneeringud on kahemõõtmelises järjendis, kus iga rida on üks broneering. Kui aega jääb, lisame broneeringu kustutamise ja muid täiendusi.
