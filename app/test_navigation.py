"""Verifica as ligações das queries e a paginação das colheitas."""
import re

from app import APP, VINTAGES_PER_PAGE, load_queries
import db


if __name__ == '__main__':
    db.connect()
    APP.config['TESTING'] = True
    client = APP.test_client()
    try:
        # Cada coluna de chave deve ligar a um registo existente.
        for number, keys in enumerate((1, 1, 3, 2, 1, 1, 1, 1, 2, 2), 1):
            count = len(db.execute(load_queries()[number - 1]).fetchall())
            response = client.get(f'/querie{number}')
            assert response.status_code == 200
            table = response.get_data(as_text=True).split('<table>')[1].split('</table>')[0]
            links = re.findall(r'href="([^"]+)"', table)
            assert len(links) == count * keys, number
            for link in set(links):
                assert client.get(link).status_code == 200, link

        # Todas as colheitas aparecem uma só vez, com 150 registos por página.
        expected = set(db.execute('SELECT WineID, Vintages FROM VINTAGE').fetchall())
        found = []
        pages = (len(expected) + VINTAGES_PER_PAGE - 1) // VINTAGES_PER_PAGE
        for page in range(1, pages + 1):
            response = client.get(f'/vintage?page={page}')
            assert response.status_code == 200
            rows = re.findall(r'href="/vintage/(\d+)/([^"]+)"', response.get_data(as_text=True))
            assert len(rows) == min(VINTAGES_PER_PAGE, len(expected) - len(found))
            found.extend((int(wine_id), vintage) for wine_id, vintage in rows)
        assert len(found) == len(expected)
        assert set(found) == {tuple(row) for row in expected}
        for page in ('0', '-1', 'invalid', str(pages + 1)):
            assert client.get(f'/vintage?page={page}').status_code == 404
        print('Ligações das dez queries e paginação de todas as colheitas: OK.')
    finally:
        db.close()
