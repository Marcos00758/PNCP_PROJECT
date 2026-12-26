PRAGMA foreign_keys = ON;

When just a good metric isn't enough
Last Tuesday, Rafael presented the results of a model developed to identify fraudulent transactions. His Team had worked on the project for three months and had reached a superior accuracy than the previous model used by the company.
Although the first results were promising, the analysts realised that the new model misclassified a lot of correct transactions as fraudulent. It could generate desnecessary costs and negatively affect customers experience.
Over the meeting, one of the directors asked how much it would cost to deploy the model and if it would be possible to improve the accuracy without compromising the model's performance.
Rafael explained that there wasn't enough evidence to guarantee an improvement. He recommended fitting the model and evalluating its results across different groups before deploying it.
The diretor agreed to postpone the decision until the further week, since the team presented a thorough report about the risks and possible implementation benefits.
Rafael was satisfied because he managed to defend his recommendation, recognized the model limitations and demontrated that a better metric didn't necessarily mean better results for the company.

parte b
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