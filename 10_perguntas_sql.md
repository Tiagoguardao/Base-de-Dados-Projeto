# Dez interrogações SQL para a base de dados X-Wines

As perguntas estão ordenadas por dificuldade crescente. As soluções completas
e executáveis encontram-se em `consultas.sql`.

1. **Listagem simples:** apresente o código e o nome de todos os países,
   ordenados alfabeticamente pelo nome do país.
2. **Seleção e ordenação:** quais são os vinhos tintos com ABV entre 14% e 15%,
   inclusive? Apresente nome e ABV, ordenados por ABV decrescente e depois por
   nome.
3. **Junções:** quais são os vinhos produzidos em Portugal? Apresente vinho,
   adega, região e ABV, ordenados por região e vinho.
4. **Relações muitos-para-muitos:** quais são os vinhos feitos com Cabernet
   Sauvignon e recomendados para acompanhar Beef? Apresente, sem repetições,
   vinho e adega.
5. **Agregação por país:** para cada país com pelo menos 20 vinhos, apresente o
   país, o número de vinhos (`NUM_VINHOS`) e o ABV médio (`ABV_MEDIO`).
6. **Agregação sobre castas:** quais são as castas utilizadas em pelo menos 20
   vinhos? Apresente a casta, o número de vinhos distintos e o respetivo ABV
   médio.
7. **Ausência:** quais são os países que não têm nenhum vinho do tipo
   `Sparkling`?
8. **Comparação com uma média:** quais são as adegas cujo número de vinhos é
   superior à média do número de vinhos por adega?
9. **Quantificação universal:** quais são os vinhos recomendados para acompanhar
   simultaneamente `Beef`, `Lamb` e `Poultry`? Apresente o vinho e a adega.
10. **Igualdade exata de conjuntos:** encontre pares de vinhos diferentes, de
    adegas diferentes mas do mesmo país, que tenham os mesmos atributos de
    perfil, exatamente o mesmo conjunto de castas e exatamente o mesmo conjunto
    de harmonizações. Cada par deve aparecer apenas uma vez.

## Técnicas cobertas

`SELECT`, `WHERE`, `BETWEEN`, `ORDER BY`, `DISTINCT`, junções, relações
muitos-para-muitos, `COUNT`, `AVG`, `ROUND`, `GROUP BY`, `HAVING`, CTEs,
subconsultas correlacionadas, `NOT EXISTS` e quantificação universal.
