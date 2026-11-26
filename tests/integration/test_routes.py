# ==============================================================================
# TESTS D'INTÉGRATION
# Vérifient que les routes communiquent bien entre elles (ex: Logique <-> BDD <-> Templates)
# ==============================================================================

def test_integration_login_then_book_then_points_updated(client, club_points):
    """Parcours complet : Connexion -> Page de réservation -> Achat -> Vérification."""
    r_login = client.post('/showSummary', data={'email': 'john@simplylift.co'})
    assert r_login.status_code == 200

    r_book = client.get('/book/Spring Festival/Simply Lift')
    assert r_book.status_code == 200

    points_before = club_points('Simply Lift')
    r_buy = client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '3'})
    assert r_buy.status_code == 200

    # On vérifie que la route de réservation a bien impacté la base de données
    assert club_points('Simply Lift') == points_before - 3
    
    # On vérifie que la page publique affiche bien les nouveaux points
    r_points = client.get('/points')
    assert str(points_before - 3).encode('utf-8') in r_points.data


def test_integration_booking_decrements_BOTH_club_and_competition(client, club_points, comp_places):
    """Vérifie qu'une réservation met à jour DEUX ressources différentes en même temps."""
    from server import competitions
    for comp in competitions:
        if comp['name'] == 'Spring Festival': comp['date'] = '2030-01-01 10:00:00'

    points_before = club_points('Simply Lift')
    places_before = comp_places('Spring Festival')

    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '4'})

    # Le club a perdu des points ET la compétition a perdu des places
    assert club_points('Simply Lift') == points_before - 4
    assert comp_places('Spring Festival') == places_before - 4


def test_integration_failed_purchase_changes_nothing(client, club_points, comp_places):
    """Vérifie qu'en cas d'erreur, aucune des deux ressources n'est modifiée (Rollback)."""
    p_before = club_points('Iron Temple')
    c_before = comp_places('Spring Festival')

    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Iron Temple', 'places': '999'})

    assert club_points('Iron Temple') == p_before
    assert comp_places('Spring Festival') == c_before


def test_integration_login_book_logout(client):
    """Vérifie la navigation de bout en bout."""
    assert client.get('/').status_code == 200
    assert client.post('/showSummary', data={'email': 'john@simplylift.co'}).status_code == 200
    assert client.get('/book/Spring Festival/Simply Lift').status_code == 200
    assert client.get('/logout').status_code == 302
    assert client.get('/').status_code == 200


def test_integration_booking_updates_dashboard_display(client):
    """Vérifie que le tableau de bord affiche les nouveaux points après un achat."""
    # 1. Connexion (obtention des points initiaux)
    r_login = client.post('/showSummary', data={'email': 'john@simplylift.co'})
    
    # 2. Achat de 2 places
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '2'})
    
    # 3. On recharge le tableau de bord
    r_login_after = client.post('/showSummary', data={'email': 'john@simplylift.co'})
    
    # 4. On vérifie que l'affichage HTML contient les points mis à jour (ex: 13 -> 11)
    from server import clubs
    club_pts = next(c['points'] for c in clubs if c['name'] == 'Simply Lift')
    assert str(club_pts).encode('utf-8') in r_login_after.data


def test_integration_booking_flash_message_display(client):
    """Vérifie que le message de succès apparaît bien sur la page après redirection."""
    from server import competitions
    for comp in competitions:
        if comp['name'] == 'Spring Festival': comp['date'] = '2030-01-01 10:00:00'
        
    # On utilise follow_redirects=True pour suivre la redirection après l'achat
    r_buy = client.post('/purchasePlaces', 
                        data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '1'},
                        follow_redirects=True)
    
    # Le message "Great-booking complete!" doit être affiché dans le HTML final
    assert b"Great-booking complete!" in r_buy.data


def test_integration_limit_12_places_across_routes(client, club_points):
    """Vérifie que la limite de 12 places est conservée même si on passe par plusieurs requêtes."""
    from server import clubs, competitions
    # On s'assure que le club est riche et la compétition a de la place
    for c in clubs:
        if c['name'] == 'Simply Lift': c['points'] = 50
    for comp in competitions:
        if comp['name'] == 'Spring Festival':
            comp['numberOfPlaces'] = 50
            comp['date'] = '2030-01-01 10:00:00'

    # Première requête : on réserve 10 places
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '10'})
    pts_after_10 = club_points('Simply Lift')

    # Deuxième requête : on tente d'en réserver 3 de plus (total = 13, donc doit échouer)
    client.post('/purchasePlaces', data={'competition': 'Spring Festival', 'club': 'Simply Lift', 'places': '3'})

    # Les points n'ont pas bougé depuis la première réservation
    assert club_points('Simply Lift') == pts_after_10