# Rückfragen der App (Fenster „cfDlg“) in Tests beantworten
def ja(p):
    """Bestätigt die offene Rückfrage, bei „gedrückt halten“ durch Halten. Gibt die Überschrift zurück."""
    p.wait_for_selector('#cfDlg.show #cfOk');p.wait_for_timeout(400);t=p.inner_text('#cfT')
    if p.evaluate("document.getElementById('cfOk').classList.contains('hb')"):
        r=p.locator('#cfOk').bounding_box();p.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);p.mouse.down();p.wait_for_timeout(1300);p.mouse.up();p.wait_for_timeout(1600)
    else:p.click('#cfOk');p.wait_for_timeout(350)
    return t
