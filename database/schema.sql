PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS Usuario(id INTEGER PRIMARY KEY,nome TEXT NOT NULL,email TEXT NOT NULL UNIQUE,senha_hash TEXT NOT NULL,perfil TEXT NOT NULL CHECK(perfil IN ('coordenador','voluntario')));
CREATE TABLE IF NOT EXISTS Animal(id INTEGER PRIMARY KEY,nome TEXT NOT NULL,especie TEXT NOT NULL,sexo TEXT NOT NULL,porte TEXT NOT NULL,idade TEXT,resgate DATE NOT NULL,situacao TEXT NOT NULL CHECK(situacao IN ('tratamento','disponivel','adotado')),observacoes TEXT,usuario_id INTEGER NOT NULL REFERENCES Usuario(id));
CREATE TABLE IF NOT EXISTS Contato(id INTEGER PRIMARY KEY,nome TEXT NOT NULL,telefone TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS Adocao(id INTEGER PRIMARY KEY,animal_id INTEGER NOT NULL REFERENCES Animal(id),contato_id INTEGER NOT NULL REFERENCES Contato(id),usuario_id INTEGER NOT NULL REFERENCES Usuario(id),data DATE NOT NULL,devolucao DATE);
CREATE UNIQUE INDEX IF NOT EXISTS adocao_ativa ON Adocao(animal_id) WHERE devolucao IS NULL;
CREATE TABLE IF NOT EXISTS Produto(id INTEGER PRIMARY KEY,nome TEXT NOT NULL UNIQUE,unidade TEXT NOT NULL CHECK(unidade IN ('kg','L','un')),minimo NUMERIC NOT NULL CHECK(minimo>=0));
CREATE TABLE IF NOT EXISTS Movimento(id INTEGER PRIMARY KEY,produto_id INTEGER NOT NULL REFERENCES Produto(id),contato_id INTEGER REFERENCES Contato(id),usuario_id INTEGER NOT NULL REFERENCES Usuario(id),tipo TEXT NOT NULL CHECK(tipo IN ('entrada','saida')),quantidade NUMERIC NOT NULL CHECK(quantidade>0),data DATE NOT NULL,observacao TEXT);
