--@(#) script.ddl

CREATE TABLE 2 Esybių klasės.Naudotojas
(
	vardas varchar (255) NOT NULL,
	pavarde varchar (255) NOT NULL,
	elPastas varchar (255) NOT NULL,
	prisijungimoVardas varchar (255) NOT NULL,
	slaptazodis varchar (255) NOT NULL,
	role varchar (255) NOT NULL,
	sukurimoData date DEFAULT CURRENT_DATE NOT NULL,
	id_Naudotojas int NOT NULL,
	atlyginimas float NULL,
	idarbinimoData date NULL,
	darboTelefonas varchar (255) NULL,
	kvalifikacija varchar (255) NULL,
	maxUzsakymuSkaicius int NULL,
	darboStazas int NULL,
	valandinisIkainis float NULL,
	uzimtas boolean DEFAULT false,
	fk_Vadybininkasid_Naudotojas,
	sutinkaGautiPranesimus boolean DEFAULT false,
	adresas varchar (255) NULL,
	typeSelector,
	PRIMARY KEY(id_Naudotojas),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and atlyginimas is not null)),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and idarbinimoData is not null)),
	CHECK((typeSelector <> 'Vadybininkas') or (typeSelector = 'Vadybininkas' and darboTelefonas is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and kvalifikacija is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and maxUzsakymuSkaicius is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and darboStazas is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and valandinisIkainis is not null)),
	CHECK((typeSelector <> 'Meistras') or (typeSelector = 'Meistras' and uzimtas is not null)),
	CHECK((typeSelector <> 'Klientas') or (typeSelector = 'Klientas' and sutinkaGautiPranesimus is not null)),
	CHECK((typeSelector <> 'Klientas') or (typeSelector = 'Klientas' and adresas is not null)),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas)
);

CREATE TABLE 2 Esybių klasės.Automobilis
(
	vin varchar (255) NOT NULL,
	valstybinisNr varchar (255) NOT NULL,
	marke varchar (255) NOT NULL,
	modelis varchar (255) NOT NULL,
	pagaminimoMetai date,
	rida int,
	kuroTipas varchar (255),
	vinPatikrintas boolean DEFAULT false NOT NULL,
	id_Automobilis int NOT NULL,
	fk_Klientasid_Naudotojas NOT NULL,
	fk_Vadybininkasid_Naudotojas NOT NULL,
	PRIMARY KEY(id_Automobilis),
	CONSTRAINT valdo FOREIGN KEY(fk_Klientasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas)
);

CREATE TABLE 2 Esybių klasės.Dalis
(
	pavadinimas varchar (255) NOT NULL,
	gamintojas varchar (255),
	katalogoNr int,
	kaina float NOT NULL,
	likutis int DEFAULT 0 NOT NULL,
	minimalusLikutis int DEFAULT 0 NOT NULL,
	prognozuojamasPoreikis int,
	vieta varchar (255),
	id_Dalis int NOT NULL,
	fk_Vadybininkasid_Naudotojas NOT NULL,
	fk_Meistrasid_Naudotojas NOT NULL,
	PRIMARY KEY(id_Dalis),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas)
);

CREATE TABLE 2 Esybių klasės.Paslauga
(
	pavadinimas varchar (255),
	aprasymas varchar (255),
	kaina float,
	trukmeValandomis float,
	reikalingaKvalifikacija varchar (255),
	id_Paslauga int NOT NULL,
	fk_Vadybininkasid_Naudotojas NOT NULL,
	PRIMARY KEY(id_Paslauga),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas)
);

CREATE TABLE 2 Esybių klasės.DaliesPrognoze
(
	data date NOT NULL,
	kiekis int NOT NULL,
	patikimumas float NOT NULL,
	id_DaliesPrognoze int NOT NULL,
	fk_Dalisid_Dalis NOT NULL,
	PRIMARY KEY(id_DaliesPrognoze),
	CONSTRAINT turi FOREIGN KEY(fk_Dalisid_Dalis) REFERENCES 2 Esybių klasės.Dalis (id_Dalis)
);

CREATE TABLE 2 Esybių klasės.Vizitas
(
	data date NOT NULL,
	laikas date NOT NULL,
	problemosAprasymas varchar (255),
	busena varchar (255) DEFAULT 'Suplanuotas' NOT NULL,
	sukurimoData date DEFAULT CURRENT_DATE NOT NULL,
	id_Vizitas int NOT NULL,
	fk_Vadybininkasid_Naudotojas NULL,
	fk_Klientasid_Naudotojas NOT NULL,
	fk_Automobilisid_Automobilis NOT NULL,
	PRIMARY KEY(id_Vizitas),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas),
	CONSTRAINT turi FOREIGN KEY(fk_Automobilisid_Automobilis) REFERENCES 2 Esybių klasės.Automobilis (id_Automobilis)
);

CREATE TABLE 2 Esybių klasės.Uzsakymas
(
	sukurimoData date DEFAULT CURRENT_DATE NOT NULL,
	planuojamaPabaigosData date,
	busena varchar (255) DEFAULT 'Naujas' NOT NULL,
	bendraKaina float DEFAULT 0.0 NOT NULL,
	pastaba varchar (255),
	id_Uzsakymas int NOT NULL,
	fk_Vadybininkasid_Naudotojas NOT NULL,
	fk_Meistrasid_Naudotojas NULL,
	fk_Vizitasid_Vizitas NOT NULL,
	PRIMARY KEY(id_Uzsakymas),
	UNIQUE(fk_Vizitasid_Vizitas),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas),
	CONSTRAINT susietas su FOREIGN KEY(fk_Vizitasid_Vizitas) REFERENCES 2 Esybių klasės.Vizitas (id_Vizitas)
);

CREATE TABLE 2 Esybių klasės.Saskaita
(
	israsymoData date DEFAULT CURRENT_DATE NOT NULL,
	apmokejimoTerminas date NOT NULL,
	suma float NOT NULL,
	pvmSuma float NOT NULL,
	busena varchar (255) DEFAULT 'Neapmoketa' NOT NULL,
	stripeMokejimoId integer,
	apmokejimoData date,
	id_Saskaita int NOT NULL,
	fk_Uzsakymasid_Uzsakymas NOT NULL,
	fk_Vadybininkasid_Naudotojas NOT NULL,
	PRIMARY KEY(id_Saskaita),
	UNIQUE(fk_Uzsakymasid_Uzsakymas),
	CONSTRAINT apmokestinamas FOREIGN KEY(fk_Uzsakymasid_Uzsakymas) REFERENCES 2 Esybių klasės.Uzsakymas (id_Uzsakymas),
	CONSTRAINT valdo FOREIGN KEY(fk_Vadybininkasid_Naudotojas) REFERENCES 2 Esybių klasės.Naudotojas (id_Naudotojas)
);

CREATE TABLE 2 Esybių klasės.UzsakymoPaslauga
(
	fk_Paslaugaid_Paslauga NOT NULL,
	fk_Uzsakymasid_Uzsakymas NOT NULL,
	PRIMARY KEY(fk_Paslaugaid_Paslauga, fk_Uzsakymasid_Uzsakymas),
	CONSTRAINT turi FOREIGN KEY(fk_Paslaugaid_Paslauga) REFERENCES 2 Esybių klasės.Paslauga (id_Paslauga)
);

CREATE TABLE 2 Esybių klasės.Mokejimas
(
	data date NOT NULL,
	suma float NOT NULL,
	budas varchar (255) NOT NULL,
	stripeId int,
	id_Mokejimas int NOT NULL,
	fk_Saskaitaid_Saskaita NOT NULL,
	PRIMARY KEY(id_Mokejimas),
	CONSTRAINT apmokama FOREIGN KEY(fk_Saskaitaid_Saskaita) REFERENCES 2 Esybių klasės.Saskaita (id_Saskaita)
);
