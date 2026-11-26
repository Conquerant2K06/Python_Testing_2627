# ---------- ROUTE : GET / ----------
def test_index_returns_200(client):
    r = client.get('/')
    assert r.status_code == 200

def test_index_contains_login_form(client):
    r = client.get('/')
    assert b'name="email"' in r.data
    assert b'action="/showSummary"' in r.data

# ---------- ROUTE : POST /showSummary ----------
def test_show_summary_valid_email(client):
    r = client.post('/showSummary', data={'email': 'john@simplylift.co'})
    assert r.status_code == 200

def test_show_summary_invalid_email_redirects(client):
    r = client.post('/showSummary', data={'email': 'inconnu@test.com'})
    assert r.status_code == 302

def test_show_summary_empty_email(client):
    r = client.post('/showSummary', data={'email': ''})
    assert r.status_code == 302

def test_show_summary_missing_field(client):
    r = client.post('/showSummary', data={})
    assert r.status_code == 302  # Ne doit pas crasher (500)

def test_show_summary_email_case_sensitive(client):
    # On vérifie que le serveur ne fait pas de recherche insensible à la casse (comportement par défaut)
    r = client.post('/showSummary', data={'email': 'JOHN@SIMPLYLIFT.CO'})
    assert r.status_code == 302 

# ---------- ROUTE : GET /logout ----------
def test_logout_redirects_to_index(client):
    r = client.get('/logout')
    assert r.status_code == 302
    assert '/' in r.headers['Location']

# ---------- ROUTE : GET /points ----------
def test_points_page_returns_200(client):
    r = client.get('/points')
    assert r.status_code == 200

def test_points_page_displays_club_names(client):
    from server import clubs
    r = client.get('/points')
    for club in clubs:
        assert club['name'].encode('utf-8') in r.data

def test_points_page_displays_club_points(client):
    from server import clubs
    r = client.get('/points')
    for club in clubs:
        assert str(club['points']).encode('utf-8') in r.data

# ---------- ROUTE : GET /book/<competition>/<club> ----------
def test_book_page_valid_data(client):
    r = client.get('/book/Spring Festival/Simply Lift')
    assert r.status_code == 200

def test_book_page_invalid_club(client):
    r = client.get('/book/Spring Festival/Club Fantôme')
    assert r.status_code == 302

def test_book_page_invalid_competition(client):
    r = client.get('/book/Compétition Fantôme/Simply Lift')
    assert r.status_code == 302

def test_book_page_both_invalid(client):
    r = client.get('/book/Compétition Fantôme/Club Fantôme')
    assert r.status_code == 302

# ---------- ROUTE : POST /purchasePlaces (Sécurité & Robustesse) ----------
def test_purchase_missing_all_fields(client):
    r = client.post('/purchasePlaces', data={})
    assert r.status_code == 302

def test_purchase_invalid_club(client):
    r = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Fantôme', 'places': '1'})
    assert r.status_code == 302

def test_purchase_invalid_competition(client):
    r = client.post('/purchasePlaces', data={'competition': 'Fantôme', 'club': 'Simply Lift', 'places': '1'})
    assert r.status_code == 302

def test_purchase_places_not_a_number(client):
    r = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': 'abc'})
    assert r.status_code == 302 # Redirigé, pas de crash

def test_purchase_places_negative(client, club_points):
    before = club_points('Simply Lift')
    r = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '-2'})
    assert r.status_code == 302
    assert club_points('Simply Lift') == before

def test_purchase_places_zero(client, club_points):
    before = club_points('Simply Lift')
    r = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '0'})
    assert r.status_code == 302
    assert club_points('Simply Lift') == before

def test_purchase_more_than_available_places(client, comp_places):
    before = comp_places('Spring Festival')
    r = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '9999'})
    assert r.status_code == 302
    assert comp_places('Spring Festival') == before