-- ============================================================================
-- Seed inicial da tabela `items` (30 itens - compatível com SQLite)
--
-- Pré-requisito: executar `database/seed_item_types.sql` antes deste arquivo
-- para que a subconsulta `(SELECT id FROM item_types WHERE name = ...)`
-- encontre os IDs correspondentes de cada categoria.
--
-- Idempotência: utiliza `WHERE NOT EXISTS` pelo `name` para evitar duplicação
-- caso o script seja executado mais de uma vez.
-- ============================================================================

WITH seed_items (type_name, name, description, price, available) AS (
    VALUES
        -- --------------------------------------------------------------------
        -- 1. Lanches (5 itens)
        -- --------------------------------------------------------------------
        ('Lanches', 'Smash Burger Artesanal Duplo', 'Dois blends bovinos de 100g, queijo cheddar inglês, cebola caramelizada e molho especial no pão brioche.', 34.90, 1),
        ('Lanches', 'Classic Salad Burger', 'Hambúrguer artesanal de 160g, queijo prato derretido, alface americana, tomate caqui e maionese da casa.', 29.90, 1),
        ('Lanches', 'Bacon BBQ Monster', 'Blend de 180g na brasa, fatias crocantes de bacon defumado, cheddar cremoso, onion rings e molho barbecue.', 38.50, 1),
        ('Lanches', 'Chicken Crispy Sandwich', 'Sobrecoxa de frango empanada crocante, coleslaw cremoso, picles artesanal e molho honey mustard no brioche.', 31.00, 1),
        ('Lanches', 'Veggie Grão-de-Bico Burger', 'Hambúrguer artesanal de grão-de-bico com especiarias, queijo coalho grelhado, rúcula e aioli de ervas.', 32.50, 1),

        -- --------------------------------------------------------------------
        -- 2. Pizzas (5 itens)
        -- --------------------------------------------------------------------
        ('Pizzas', 'Pizza Margherita Napoletana', 'Massa de fermentação natural 48h, molho de tomate pelati, mozzarella de búfala e manjericão fresco.', 58.00, 1),
        ('Pizzas', 'Pizza Calabresa Artesanal', 'Molho de tomate italiano, mozzarella, linguiça calabresa curada fatiada, cebola roxa e azeitonas pretas.', 54.90, 1),
        ('Pizzas', 'Pizza Quatro Queijos', 'Combinação cremosa de mozzarella, provolone defumado, gorgonzola dolce e parmesão curado 12 meses.', 62.00, 1),
        ('Pizzas', 'Pizza Pepperoni Crispy', 'Base de tomate pelati, dupla camada de mozzarella e fatias de pepperoni levemente picante.', 64.50, 1),
        ('Pizzas', 'Pizza Portuguesa Tradicional', 'Molho de tomate, mozzarella, presunto cozido, ovos, cebola, ervilhas frescas, palmito e azeitonas.', 59.90, 0),

        -- --------------------------------------------------------------------
        -- 3. Japonesa (5 itens)
        -- --------------------------------------------------------------------
        ('Japonesa', 'Combo Poke Salmão Tropical', 'Arroz gohan, cubos de salmão fresco, manga, cream cheese, sunomono, crispy de couve e molho tarê.', 46.50, 1),
        ('Japonesa', 'Combinado Sushi & Sashimi (24 peças)', 'Seleção do chef com 8 sashimis de salmão, 6 niguiris variados, 6 uramakis filadélfia e 4 hossomakis.', 74.90, 1),
        ('Japonesa', 'Temaki Salmão Completo', 'Cone de alga nori crocante recheado com arroz temperado, salmão fresco em cubos, cream cheese e cebolinha.', 28.90, 1),
        ('Japonesa', 'Hot Roll Filadélfia (10 unidades)', 'Uramaki empanado em farinha panko crocante com salmão, cream cheese, cebolinha e cobertura de tarê.', 32.00, 1),
        ('Japonesa', 'Yakissoba Clássico Misto', 'Macarrão oriental salteado na wok com tiras de carne, frango, legumes frescos e molho shoyu especial.', 41.90, 1),

        -- --------------------------------------------------------------------
        -- 4. Acompanhamentos (5 itens)
        -- --------------------------------------------------------------------
        ('Acompanhamentos', 'Batata Rústica com Alecrim & Páprica', 'Porção generosa de batatas crocantes temperadas com ervas finas e maionese de alho assado.', 22.00, 1),
        ('Acompanhamentos', 'Onion Rings Crocantes (12 unidades)', 'Anéis de cebola empanados e dourados, servidos com molho barbecue defumado da casa.', 24.50, 1),
        ('Acompanhamentos', 'Nuggets Artesanais de Frango (10 unid.)', 'Cubos de peito de frango temperados e empanados na panko, acompanhados de molho ranch.', 25.90, 1),
        ('Acompanhamentos', 'Dadinhos de Tapioca com Geleia de Pimenta', 'Doze cubos dourados de tapioca granulada com queijo coalho, servidos com geleia agridoce de pimenta.', 27.50, 1),
        ('Acompanhamentos', 'Sunomono Especial com Kani', 'Salada refrescante de pepino japonês agridoce com gergelim torrado e tiras de kani-kama.', 16.90, 1),

        -- --------------------------------------------------------------------
        -- 5. Sobremesas (5 itens)
        -- --------------------------------------------------------------------
        ('Sobremesas', 'Bowl Açaí Completo 500ml', 'Açaí puro batido com banana, acompanhado de granola artesanal, leite em pó e morangos frescos.', 26.90, 1),
        ('Sobremesas', 'Brownie Belga com Calda de Chocolate', 'Fatia úmida de brownie meio amargo 70% cacau com nozes e calda quente de brigadeiro gourmet.', 19.90, 1),
        ('Sobremesas', 'Petit Gâteau de Doce de Leite', 'Bolinho quente com recheio cremoso de doce de leite argentino e bola de sorvete de creme.', 24.00, 1),
        ('Sobremesas', 'Cheesecake de Frutas Vermelhas', 'Base crocante de biscoito amanteigado, creme suave de cream cheese e calda artesanal de frutas vermelhas.', 22.50, 1),
        ('Sobremesas', 'Tiramisù Tradicional Italiano', 'Camadas de biscoito champanhe embebido em café espresso, creme mascarpone e cacau em pó.', 25.00, 0),

        -- --------------------------------------------------------------------
        -- 6. Bebidas (5 itens)
        -- --------------------------------------------------------------------
        ('Bebidas', 'Refrigerante Artesanal Cola 350ml', 'Bebida gaseificada natural com extrato de noz-de-cola, especiarias e toque cítrico.', 9.50, 0),
        ('Bebidas', 'Suco Natural de Laranja 500ml', 'Suco 100% natural espremido na hora, sem adição de açúcar ou conservantes.', 12.90, 1),
        ('Bebidas', 'Limonada Suíça com Hortelã 500ml', 'Limão taiti batido com gelo, folhas frescas de hortelã e um leve toque de leite condensado.', 13.50, 1),
        ('Bebidas', 'Chá Gelado de Pêssego 500ml', 'Infusão gelada de chá preto com extrato natural de pêssego e rodelas de limão siciliano.', 11.00, 1),
        ('Bebidas', 'Água Mineral com Gás 500ml', 'Garrafa de água mineral naturalmente gaseificada, servida bem gelada.', 6.00, 1)
)
INSERT INTO items (type_id, name, description, price, available)
SELECT
    (SELECT id FROM item_types WHERE name = s.type_name),
    s.name,
    s.description,
    s.price,
    s.available
FROM seed_items s
WHERE NOT EXISTS (
    SELECT 1 FROM items i WHERE i.name = s.name
);

-- Para conferir os 30 itens agrupados por categoria após executar:
-- SELECT i.id, t.name AS categoria, i.name, i.price, i.available
-- FROM items i
-- LEFT JOIN item_types t ON t.id = i.type_id
-- ORDER BY i.id;