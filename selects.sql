SELECT kr.nazov as kraj, ok.nazov as okres, ob.nazov as obec 
FROM Obec ob
JOIN okres ok ON ob.okres_id=ok.id
JOIN obvod obv ON ok.obvod_id=obv.id
JOIN kraj kr ON obv.kraj_id=kr.id
WHERE kr.nazov="Trenčiansky kraj"
ORDER BY kraj, okres, obec;

SELECT  s.skratka AS strana,
    SUM(p.hlasy) AS hlasy_spolu
FROM pocet_hlasov p
JOIN strana s ON p.strana_id = s.id
JOIN obec ob ON p.obec_id=ob.id
JOIN okres ok ON ob.okres_id = ok.id
WHERE ok.nazov="Ilava"
GROUP BY s.id, s.nazov, s.skratka
ORDER BY hlasy_spolu DESC;
