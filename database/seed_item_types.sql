-- ============================================================================
-- Seed inicial da tabela `item_types` (compatível com SQLite)
-- Usa `INSERT OR IGNORE` para evitar erro caso algum tipo já esteja cadastrado
-- na coluna `name` (índice único `ix_item_types_name`).
-- ============================================================================

INSERT OR IGNORE INTO item_types (name, description) VALUES
    ('Lanches', 'Hambúrgueres artesanais, sanduíches e combos especiais'),
    ('Pizzas', 'Pizzas tradicionais, gourmet e de fermentação natural'),
    ('Japonesa', 'Pokes, sushis, sashimis e combinados orientais'),
    ('Acompanhamentos', 'Porções, batatas rústicas, entradas e petiscos'),
    ('Sobremesas', 'Açaís, doces artesanais, bolos e gelatos'),
    ('Bebidas', 'Refrigerantes, sucos naturais, águas e bebidas artesanais');

-- Para conferir os registros inseridos após executar:
-- SELECT id, name, description FROM item_types ORDER BY id;