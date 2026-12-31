CREATE TABLE orgao (
    id INTEGER PRIMARY KEY,
    cnpj TEXT NOT NULL UNIQUE,
    razao_social TEXT NOT NULL,
    poder_id TEXT,
    esfera_id TEXT
);

CREATE TABLE contratacao (
    id INTEGER PRIMARY KEY,

    orgao_id INTEGER NOT NULL,

    ano INTEGER NOT NULL,
    sequencial INTEGER NOT NULL,

    numero_controle_pncp TEXT,
    numero_compra TEXT,
    processo TEXT,

    objeto_compra TEXT,

    valor_total_estimado_centavos INTEGER,
    valor_total_homologado_centavos INTEGER,

    modalidade_id INTEGER,
    modalidade_nome TEXT,

    data_publicacao TEXT,

    FOREIGN KEY (orgao_id)
        REFERENCES orgao(id),

    UNIQUE (orgao_id, ano, sequencial)
);

CREATE TABLE item (
    id INTEGER PRIMARY KEY, 
    contratacao_id INTEGER NOT NULL,
    numero_item INTEGER NOT NULL,
    descricao TEXT,
    material_ou_servico TEXT,
    quantidade INTEGER,
    unidade_medida TEXT,
    valor_unitario_estimado_centavos INTEGER,
    valor_total_estimado_centavos INTEGER,

    FOREIGN KEY (contratacao_id)
        REFERENCES contratacao(id),
    
    UNIQUE (contratacao_id, numero_item)
);

CREATE TABLE fornecedor (
    id INTEGER PRIMARY KEY,
    ni_fornecedor TEXT NOT NULL UNIQUE,
    razao_social TEXT,
    tipo_pessoa TEXT,
    porte_id INTEGER,
    porte_nome TEXT,
    natureza_juridica_id TEXT,
    natureza_juridica_nome TEXT,
    codigo_pais TEXT
);

CREATE TABLE resultado (
    id INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL,
    fornecedor_id INTEGER NOT NULL,
    sequencial_resultado INTEGER NOT NULL,
    quantidade homologada REAL,
    valor_unitario_homologado_centavos INTEGER,
    valor_total_homologado_centavos INTEGER,
    percentual_desconto REAL,
    data_resultado TEXT,
    situacao_resultado_id INTEGER,
    situacao_resultado_nome TEXT,

    FOREIGN KEY (item_id)
        REFERENCES item(id),

    FOREIGN KEY (fornecedor_id)
        REFERENCES fornecedor(id),

    UNIQUE (item_id, sequencial_resultado)

);

CREATE TABLE progresso (
    id INTEGER PRIMARY KEY,
    uf TEXT NOT NULL,
    data_inicial INTEGER NOT NULL,
    data_final INTEGER NOT NULL,
    codigo_modalidade_contratacao INTEGER NOT NULL,
    ultima_pagina INTEGER NOT NULL,

    UNIQUE (
        uf,
        data_inicial,
        data_final,
        codigo_modalidade_contratacao
    )
);
