# MaraTalk

Mala društvena mreža za trkače, posvećena 40. Beogradskom maratonu (17. i 18. april 2027). Učesnici dele iskustva sa treninga, lajkuju i komentarišu tuđe objave.

Ovaj repozitorijum sadrži samo **frontend**: čist HTML, CSS i JavaScript, bez frameworka i bez build koraka. Za rad mu je potreban poseban backend (REST API).

## Funkcije

- Registracija, prijava i odjava
- Feed objava sa učitavanjem po 20 ("Učitaj još")
- Nova objava: naslov, opis (do 500 znakova), trka (5K, 10K, polumaraton, maraton) i slika (JPG, PNG ili WebP, do 5 MB)
- Lajkovi i komentari
- Stranica "Moje objave" i brisanje sopstvenih objava
- Obaveštenja o lajkovima i komentarima (provera na 30 s), uz opciona obaveštenja u browseru dok je stranica otvorena
- Podešavanja naloga: izmena podataka, lozinke i profilne slike, brisanje naloga
- Odbrojavanje do starta i mapa mesta starta (Trg republike)
- Gosti mogu da čitaju feed i komentare, a za objave, lajkove i komentare potrebna je prijava

## Pokretanje

Potrebni su:

1. Backend pokrenut na `http://127.0.0.1:8000`, sa dozvoljenim CORS zahtevima sa adrese frontenda
2. Bilo koji statički server (primer ispod koristi Python 3)

```bash
git clone https://github.com/camparevic22/InovationProject-Frontend.git
cd InovationProject-Frontend
python3 -m http.server 5500
```

Zatim otvori <http://localhost:5500>.

Server mora da se pokrene iz korena projekta, jer stranice koriste apsolutne putanje (`/src/...`). Otvaranje `index.html` duplim klikom neće raditi.

## Podešavanje

| Šta | Gde |
|---|---|
| Adresa backenda | `API` u `src/scripts/post.js`, `API_URL` u `src/scripts/login.js` i `src/scripts/register.js` |
| Google Maps ključ (opciono) | `MAPS_KEY` u `src/scripts/dodaci.js` |
| Datum starta za odbrojavanje | `START` u `src/scripts/post.js` |

Adresa backenda se menja na sva tri mesta. Datumi i satnica u bočnoj koloni upisani su ručno u `index.html`.

## Struktura

```
.
├── index.html           # Početna: feed, dijalozi, bočna kolona
└── src/
    ├── config.js        # Trenutno prazan
    ├── pages/
    │   ├── login.html
    │   └── register.html
    ├── scripts/
    │   ├── post.js      # Zajedničke funkcije, feed, objave, lajkovi, komentari
    │   ├── nalog.js     # Podešavanja naloga i profilna slika
    │   ├── dodaci.js    # Mapa i obaveštenja
    │   ├── login.js
    │   └── register.js
    ├── styles/
    │   ├── home.css     # Početna
    │   └── style.css    # Prijava i registracija
    └── photos/          # Logo i ikonice
```

## API koji frontend očekuje

| Metoda | Putanja | Namena |
|---|---|---|
| POST | `/korisnici` | Registracija (očekuje status 201) |
| POST | `/login` | Prijava, vraća korisnika sa `idkorisnika` |
| GET, PUT, DELETE | `/korisnici/{id}` | Čitanje, izmena i brisanje naloga |
| PUT | `/korisnici/{id}/avatar` | Postavljanje ili uklanjanje profilne slike |
| POST | `/upload` | Otpremanje slike (fajl kao telo zahteva), vraća `url` |
| GET | `/posts?limit=&offset=&korisnik=&autor=` | Lista objava (`autor` je opcion) |
| POST | `/posts` | Nova objava |
| DELETE | `/posts/{id}?idkorisnika=` | Brisanje objave |
| POST | `/posts/{id}/lajk` | Dodavanje ili uklanjanje lajka |
| GET, POST | `/posts/{id}/komentari` | Čitanje i dodavanje komentara |
| GET | `/notifikacije/{id}` | Obaveštenja korisnika |

Greške se čitaju iz polja `detail` u JSON odgovoru.

## Poznata ograničenja

- Nema tokena ni sesije: prijavljeni korisnik se određuje preko `idkorisnika` iz `localStorage`, koji svako može da promeni. Pre javne upotrebe potrebna je prava autentifikacija na backendu.
- Adresa backenda je lokalna i ponavlja se u tri fajla.
