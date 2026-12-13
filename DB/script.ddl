--@(#) script.ddl

CREATE SCHEMA EsybiuKlases;

CREATE TABLE EsybiuKlases.Naudotojas
(
	vardas varchar (255) NOT NULL,
	pavarde varchar (255) NOT NULL,
	elPastas varchar (255) NOT NULL,
	prisijungimoVardas varchar (255) NOT NULL,
	slaptazodis varchar (255) NOT NULL,
	sukurimoData date NOT NULL,
	id_Naudotojas integer NOT NULL,
	atlyginimas numeric (10,2) NULL,
	idarbinimoData date NULL,
	darboTelefonas varchar (255) NULL,
	sutinkaGautiPranesimus boolean DEFAULT false,
	adresas varchar (255) NULL,
	kvalifikacija varchar (255) NULL,
	maxUzsakymuSkaicius integer DEFAULT 3,
	darboStazas integer DEFAULT 0,
	valandinisIkainis numeric (10,2) NULL,
	uzimtas boolean DEFAULT false,
	fk_Vadybininkasid_Naudotojas integer NULL,
	typeSelector varchar (255) NOT NULL,
	PRIMARY KEY(id_Naudotojas),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and atlyginimas is not null)),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and idarbinimoData is not null)),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and darboTelefonas is not null)),
	CHECK((typeSelector <> 'Klientas') or (typeSelector = 'Klientas' and sutinkaGautiPranesimus is not null)),
	CHECK((typeSelector <> 'Klientas') or (typeSelector = 'Klientas' and adresas is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and kvalifikacija is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and maxUzsakymuSkaicius is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and darboStazas is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and valandinisIkainis is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and uzimtas is not null)),
	CONSTRAINT administruoja FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas)
);

CREATE TABLE EsybiuKlases.Automobilis
(
	vin varchar (17) NOT NULL,
	valstybinisNr varchar (10) NOT NULL,
	marke varchar (255) NOT NULL,
	modelis varchar (255) NOT NULL,
	pagaminimoMetai smallint NULL,
	rida integer NULL,
	kuroTipas varchar (255) NULL,
	vinPatikrintas boolean DEFAULT false NOT NULL,
	id_Automobilis integer NOT NULL,
	fk_Klientasid_Naudotojas integer NOT NULL,
	fk_Vadybininkasid_Naudotojas integer NULL,
	PRIMARY KEY(id_Automobilis),
	CONSTRAINT iveda FOREIGN KEY(fk_Klientasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas),
	CONSTRAINT registruoja FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas)
);

CREATE TABLE EsybiuKlases.Dalis
(
	pavadinimas varchar (255) NOT NULL,
	gamintojas varchar (255) NULL,
	katalogoNr varchar (50) NOT NULL,
	kaina numeric (10,2) NOT NULL,
	likutis integer DEFAULT 0 NOT NULL,
	minimalusLikutis integer DEFAULT 0 NOT NULL,
	prognozuojamasPoreikis integer NULL,
	vieta varchar (255) NULL,
	id_Dalis integer NOT NULL,
	fk_Vadybininkasid_Naudotojas integer NOT NULL,
	PRIMARY KEY(id_Dalis),
	CONSTRAINT inventorizuoja FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas)
);

CREATE TABLE EsybiuKlases.Paslauga
(
	pavadinimas varchar (255) NOT NULL,
	aprasymas varchar (1000) NULL,
	kaina numeric (10,2) NOT NULL,
	trukmeValandomis numeric (5,2) DEFAULT 1 NOT NULL,
	reikalingaKvalifikacija varchar (255) NULL,
	id_Paslauga integer NOT NULL,
	fk_Vadybininkasid_Naudotojas integer NOT NULL,
	PRIMARY KEY(id_Paslauga),
	CONSTRAINT kuria FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas)
);

CREATE TABLE EsybiuKlases.DaliesPrognoze
(
	data date NOT NULL,
	kiekis integer DEFAULT 0 NOT NULL,
	patikimumas numeric (4,3) DEFAULT 0 NOT NULL,
	pakankaDuomenu boolean DEFAULT true NOT NULL,
	id_DaliesPrognoze integer NOT NULL,
	fk_Dalisid_Dalis integer NOT NULL,
	PRIMARY KEY(id_DaliesPrognoze),
	CONSTRAINT gauna FOREIGN KEY(fk_Dalisid_Dalis) REFERENCES EsybiuKlases.Dalis (id_Dalis)
);

CREATE TABLE EsybiuKlases.Vizitas
(
	data date NOT NULL,
	laikas time NOT NULL,
	problemosAprasymas varchar (1000) NULL,
	sukurimoData date NOT NULL,
	busena varchar (20) NOT NULL,
	id_Vizitas integer NOT NULL,
	fk_Vadybininkasid_Naudotojas integer NULL,
	fk_Automobilisid_Automobilis integer NOT NULL,
	PRIMARY KEY(id_Vizitas),
	CHECK(busena IN ('suplanuotas','patvirtintas','atliktas','atsauktas')),
	CONSTRAINT sukuria FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas),
	CONSTRAINT turi FOREIGN KEY(fk_Automobilisid_Automobilis) REFERENCES EsybiuKlases.Automobilis (id_Automobilis)
);

CREATE TABLE EsybiuKlases.Uzsakymas
(
	sukurimoData date NOT NULL,
	planuojamaPabaigosData date NULL,
	bendraKaina numeric (10,2) DEFAULT 0 NOT NULL,
	pastaba varchar (1000) NULL,
	busena varchar (20) NOT NULL,
	id_Uzsakymas integer NOT NULL,
	fk_Vizitasid_Vizitas integer NOT NULL,
	fk_Meistrasid_Naudotojas integer NULL,
	fk_Vadybininkasid_Naudotojas integer NOT NULL,
	PRIMARY KEY(id_Uzsakymas),
	UNIQUE(fk_Vizitasid_Vizitas),
	CHECK(busena IN ('naujas','vykdomas','laukiaDaliu','atliktas')),
	CONSTRAINT itrauktas FOREIGN KEY(fk_Vizitasid_Vizitas) REFERENCES EsybiuKlases.Vizitas (id_Vizitas),
	CONSTRAINT redaguoja FOREIGN KEY(fk_Meistrasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas),
	CONSTRAINT prideda FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas)
);

CREATE TABLE EsybiuKlases.Saskaita
(
	israsymoData date NOT NULL,
	apmokejimoTerminas date NOT NULL,
	suma numeric (10,2) NOT NULL,
	pvmSuma numeric (10,2) NOT NULL,
	apmokejimoData date NULL,
	busena varchar (20) NOT NULL,
	id_Saskaita integer NOT NULL,
	fk_Vadybininkasid_Naudotojas integer NOT NULL,
	fk_Uzsakymasid_Uzsakymas integer NOT NULL,
	PRIMARY KEY(id_Saskaita),
	UNIQUE(fk_Uzsakymasid_Uzsakymas),
	CHECK(busena IN ('neapmoketa','apmoketa')),
	CONSTRAINT israso FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES EsybiuKlases.Naudotojas (id_Naudotojas),
	CONSTRAINT apmokestinamas FOREIGN KEY(fk_Uzsakymasid_Uzsakymas) REFERENCES EsybiuKlases.Uzsakymas (id_Uzsakymas)
);

CREATE TABLE EsybiuKlases.UzsakymoDalis
(
	kiekis integer DEFAULT 1 NOT NULL,
	fk_Dalisid_Dalis integer NOT NULL,
	fk_Uzsakymasid_Uzsakymas integer NOT NULL,
	PRIMARY KEY(fk_Dalisid_Dalis, fk_Uzsakymasid_Uzsakymas),
	CONSTRAINT yra FOREIGN KEY(fk_Dalisid_Dalis) REFERENCES EsybiuKlases.Dalis (id_Dalis),
	CONSTRAINT naudoja FOREIGN KEY(fk_Uzsakymasid_Uzsakymas) REFERENCES EsybiuKlases.Uzsakymas (id_Uzsakymas)
);

CREATE TABLE EsybiuKlases.UzsakymoPaslauga
(
	fk_Paslaugaid_Paslauga integer NOT NULL,
	fk_Uzsakymasid_Uzsakymas integer NOT NULL,
	PRIMARY KEY(fk_Paslaugaid_Paslauga, fk_Uzsakymasid_Uzsakymas),
	CONSTRAINT itraukia FOREIGN KEY(fk_Paslaugaid_Paslauga) REFERENCES EsybiuKlases.Paslauga (id_Paslauga),
	CONSTRAINT itraukiama FOREIGN KEY(fk_Uzsakymasid_Uzsakymas) REFERENCES EsybiuKlases.Uzsakymas (id_Uzsakymas)
);

CREATE TABLE EsybiuKlases.Mokejimas
(
	data date NOT NULL,
	suma numeric (10,2) NOT NULL,
	budas varchar (30) NOT NULL,
	stripeId varchar (255) NULL,
	id_Mokejimas integer NOT NULL,
	fk_Saskaitaid_Saskaita integer NOT NULL,
	PRIMARY KEY(id_Mokejimas),
	CONSTRAINT apmokama FOREIGN KEY(fk_Saskaitaid_Saskaita) REFERENCES EsybiuKlases.Saskaita (id_Saskaita)
);
