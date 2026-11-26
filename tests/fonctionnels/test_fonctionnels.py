# ---------- Connexion ----------
def test_feature_login_displays_welcome_message(client):
    r = client.post('/showSummary', data={'email': 'john@simplylift.co'})
    assert b"Vos points" in r.data

# ---------- Réservations valides ----------
def test_feature_book_1_place(client, club_points, comp_places):
    p_before = club_points('Simply Lift')
    c_before = comp_places('Spring Festival')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '1'})
    assert club_points('Simply Lift') == p_before - 1
    assert comp_places('Spring Festival') == c_before - 1

def test_feature_book_multiple_places(client, club_points, comp_places):
    p_before = club_points('Simply Lift')
    c_before = comp_places('Spring Festival')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '3'})
    assert club_points('Simply Lift') == p_before - 3
    assert comp_places('Spring Festival') == c_before - 3

def test_feature_book_exact_points_left(client, club_points):
    # On force le club à avoir exactement 2 points
    for c in __import__('server').clubs:
        if c['name'] == 'Iron Temple': c['points'] = 2
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Iron Temple', 'places': '2'})
    assert club_points('Iron Temple') == 0

# ---------- Règle des 12 places ----------
def test_feature_book_exactly_12_places(client, club_points, comp_places):
    for c in __import__('server').clubs:
        if c['name'] == 'Simply Lift': c['points'] = 50
    for comp in __import__('server').competitions:
        if comp['name'] == 'Spring Festival':
            comp['numberOfPlaces'] = 50
            comp['date'] = '2030-01-01 10:00:00'
    p_before = club_points('Simply Lift')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '12'})
    assert club_points('Simply Lift') == p_before - 12

def test_feature_cannot_book_13_places(client, club_points):
    for c in __import__('server').clubs:
        if c['name'] == 'Simply Lift': c['points'] = 50
    p_before = club_points('Simply Lift')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '13'})
    assert club_points('Simply Lift') == p_before

def test_feature_cannot_book_12_then_1_more(client, club_points):
    for c in __import__('server').clubs:
        if c['name'] == 'Simply Lift': c['points'] = 50
    for comp in __import__('server').competitions:
        if comp['name'] == 'Spring Festival':
            comp['numberOfPlaces'] = 50
            comp['date'] = '2030-01-01 10:00:00'
    
    # Première réservation de 12
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '12'})
    p_after_12 = club_points('Simply Lift')
    
    # Deuxième réservation de 1 (doit échouer car total > 12)
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '1'})
    assert club_points('Simply Lift') == p_after_12

# ---------- Fonds insuffisants ----------
def test_feature_cannot_book_if_too_poor(client, club_points):
    p_before = club_points('Iron Temple')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Iron Temple', 'places': '10'})
    assert club_points('Iron Temple') == p_before

# ---------- Dates ----------
def test_feature_cannot_book_past_competition(client, comp_places):
    for comp in __import__('server').competitions:
        if comp['name'] == 'Spring Festival': comp['date'] = '2000-01-01 10:00:00'
    c_before = comp_places('Spring Festival')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '1'})
    assert comp_places('Spring Festival') == c_before

def test_feature_cannot_book_full_competition(client, comp_places):
    for comp in __import__('server').competitions:
        if comp['name'] == 'Spring Festival': 
            comp['numberOfPlaces'] = 0
            comp['date'] = '2030-01-01 10:00:00'
    c_before = comp_places('Spring Festival')
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '1'})
    assert comp_places('Spring Festival') == c_before