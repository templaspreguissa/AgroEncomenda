-- Banco do AgroEncomenda (SQLite). Criado na primeira execução do app.py.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuario (
    id          INTEGER PRIMARY KEY,
    nome        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    senha_hash  TEXT NOT NULL,
    tipo        TEXT NOT NULL CHECK (tipo IN ('consumidor', 'produtor', 'comercio')),
    cidade      TEXT NOT NULL,
    criado_em   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS produtor (
    id      INTEGER PRIMARY KEY,
    nome    TEXT NOT NULL UNIQUE,
    cidade  TEXT NOT NULL,
    tipo    TEXT NOT NULL,
    formas  TEXT NOT NULL            -- separadas por "|"
);

CREATE TABLE IF NOT EXISTS produto (
    id                INTEGER PRIMARY KEY,
    categoria         TEXT NOT NULL,
    nome              TEXT NOT NULL,
    preco_consumidor  REAL NOT NULL,
    unidade           TEXT NOT NULL,
    preco_loja        REAL,
    min_loja          INTEGER,
    quantidade        INTEGER NOT NULL,
    local             TEXT NOT NULL,
    produtor_id       INTEGER NOT NULL REFERENCES produtor (id),
    data              TEXT NOT NULL,
    inspecao          INTEGER NOT NULL DEFAULT 0,
    regra_venda       TEXT NOT NULL,
    registro          TEXT
);

-- dono_id vazio = encomenda de demonstração (as propostas recebem resposta simulada)
CREATE TABLE IF NOT EXISTS encomenda (
    id          INTEGER PRIMARY KEY,
    titulo      TEXT NOT NULL,
    categoria   TEXT NOT NULL,
    quantidade  TEXT NOT NULL,
    cidade      TEXT NOT NULL,
    prazo       TEXT NOT NULL,
    comprador   TEXT NOT NULL,
    dono_id     INTEGER REFERENCES usuario (id),
    status      TEXT NOT NULL DEFAULT 'Aberta' CHECK (status IN ('Aberta', 'Fechada'))
);

-- Pedido sobre um produto (encomenda_id vazio) ou proposta de produtor para uma encomenda
CREATE TABLE IF NOT EXISTS proposta (
    id            INTEGER PRIMARY KEY,
    usuario_id    INTEGER NOT NULL REFERENCES usuario (id),
    encomenda_id  INTEGER REFERENCES encomenda (id),
    produto       TEXT NOT NULL,
    produtor      TEXT NOT NULL,     -- a outra parte: produtor do produto ou comprador da encomenda
    quantidade    TEXT NOT NULL,
    valor_unit    REAL NOT NULL,
    total         REAL NOT NULL,
    data          TEXT NOT NULL,
    transporte    TEXT,
    pagamento     TEXT,
    mensagem      TEXT,
    status        TEXT NOT NULL DEFAULT 'Pendente',
    data_envio    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pergunta (
    id          INTEGER PRIMARY KEY,
    usuario_id  INTEGER NOT NULL REFERENCES usuario (id),
    produtor    TEXT NOT NULL,
    assunto     TEXT NOT NULL,
    texto       TEXT NOT NULL,
    resposta    TEXT,
    data_envio  TEXT NOT NULL
);
