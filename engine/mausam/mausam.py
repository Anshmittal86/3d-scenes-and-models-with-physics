"""The numbers of each weather. Change a number, re-run sim/draw: that is a new weather.
hawa: steady wind (m/s), jhonke: gusts (time s, extra m/s, width s), lachak: how far limbs, branches, twigs, shoots give; fadfad: leaf flutter (still air, per m/s)
dhund: fog (density per m, height it thins out over m, brightness of the horizon it takes, how much the sun glows in it, how patchy)"""
MAUSAM = dict(
 dhoop=dict(chhaant=2.6, hawa=.75, jhonke=[(2.6, 1.3, 1.0), (6.1, 1.7, 1.0)], lachak=(1.6, 1.3, 1.1, 1.), push=.75, slide=.5, dhund=(.0075, 5., .75, 1.1, .25), kiran=.55, bloom=.42, sat=1.10, con=1.06, warm=(1.03, 1., .95), dof=1.7, girta=('pankh', 150),
   radha=dict(x=1395, s=.93, bot=1130, d=3.0, key=(-.55, .35, .75), kc=(1.25, 1.08, .90), rim=1.0)),
 aandhi=dict(ujala=1.65, chhaant=2.6, hawa=4.2, chaal=11., jhonke=[(1.2, 2.5, .7), (3.6, 5.0, 1.0), (6.4, 4.2, .9)], lachak=(3.2, 2.0, 1.5, 1.2), jhool=.30, fadfad=(.08, .035), push=.55, slide=-.4, dhund=(.034, 9., .92, .8, .85), kiran=.22, bloom=.30, sat=1.02, con=1.08, warm=(1.02, 1., .97), dof=1.5, girta=('tinke', 520),
   radha=dict(x=1330, s=.93, bot=1130, d=3.0, key=(.5, .3, .8), kc=(1.15, 1.02, .90), rim=.8)),
 baarish=dict(ujala=1.15, chhaant=2.6, hawa=1.7, chaal=7., jhonke=[(1.4, 1.2, .8), (4.4, 2.8, 1.0), (7., 1.6, .8)], lachak=(2., 1.6, 1.3, 1.1), fadfad=(.10, .07), push=.6, slide=.45, dhund=(.017, 18., .80, .3, .35), kiran=0., bloom=.26, sat=1.10, con=1.08, warm=(.97, 1., 1.05), dof=1.4, girta=None, paani=1, boondein=950, naav=(-.75, 2.35, .35), barsaat=1., bijli=((4.55, 1.), (4.68, .35), (4.80, .75), (5.02, .22)),
   radha=dict(x=1400, s=.93, bot=1130, d=3.0, key=(-.5, .4, .75), kc=(1.12, 1.10, 1.08), kg=.72, rim=1.1)),
 kohra=dict(ujala=1.22, hawa=.35, chaal=2.5, jhonke=[(3., .55, 1.4), (6.6, .6, 1.2)], lachak=(14., 3., 1.6, 1.2), jhool=2.2, fadfad=(.05, .10), push=1.05, slide=.3, dhund=(.034, 6., 1.0, 1.5, .42), kiran=1.0, bloom=.42, sat=1.12, con=1.10, warm=(.985, 1., 1.03), dof=1.6, girta=('baanspatte', 16),
   radha=dict(x=1430, s=.93, bot=1130, d=3.1, key=(-.6, .35, .7), kc=(1.12, 1.05, .98), tej=.92, rim=1.1)),
 barf=dict(ujala=1.55, hawa=.9, chaal=4., jhonke=[(2.4, .9, 1.1), (5.8, 1.4, 1.2)], lachak=(.35, 1.5, 1.2, .9), jhool=.7, fadfad=(.02, .02), push=.7, slide=-.45, dhund=(.011, 14., .95, 1.3, .45), kiran=.5, bloom=.34, sat=1.10, con=1.05, warm=(1., 1., 1.03), dof=1.6, girta=None, himpaat=1.,
   radha=dict(x=560, s=.93, bot=1130, d=3.0, key=(.55, .35, .75), kc=(1.12, 1.06, 1.02), kg=.42, tej=.78, rim=1.0)))
_A = dict(hawa=.55, chaal=3., lachak=(1.4, 1.2, 1.1, 1.), jhool=1.4, fadfad=(.05, .10), dof=1.3, girta=None)
MAUSAM.update(                                                              # a courtyard: by day, and at night by lamps. lau: strength of each light, when the lamps are lit (s), smoke, fireflies
 aangan_subah=dict(_A, ujala=1.0, jhonke=[(2.4, .8, 1.), (6., 1.1, 1.1)], push=.75, slide=.4, dhund=(.006, 6., .8, .8, .2), kiran=0., bloom=.34, sat=1.10, con=1.07, warm=(1.03, 1., .96), lau=dict(aag=.8, aag_tej=.55, dhuaan=.15, dhoop=.06, halo=.05, chingari=0.),
   radha=dict(x=1400, s=.93, bot=1130, d=3.0, key=(-.6, .35, .72), kc=(1.18, 1.05, .90), kg=.34, tej=.70, rim=.9)),
 chulha_subah=dict(_A, ujala=1.0, jhonke=[(3., .7, 1.), (6.4, .9, 1.1)], push=.5, slide=-.35, dhund=(.006, 6., .8, .8, .2), kiran=0., bloom=.34, sat=1.10, con=1.07, warm=(1.03, 1., .96), lau=dict(aag=1., aag_tej=.75, aag_ghana=.7, dhuaan=.20, dhoop=.06, halo=.08, chingari=.4),
   radha=dict(x=1455, s=.93, bot=1130, d=2.7, key=(-.6, .35, .72), kc=(1.18, 1.05, .90), kg=.34, tej=.70, rim=.9)),
 aangan_raat=dict(_A, ujala=1.2, jhonke=[(3.4, .5, .9), (6.6, .7, 1.)], push=.8, slide=-.4, dhund=(.004, 6., .8, .2, .2), kiran=0., bloom=.55, sat=1.06, con=1.04, warm=(1., 1., 1.), lau=dict(diye=1., chulha=.75, jalna=(1.2, 5.2), aag=.95, aag_tej=.42, aag_ghana=.95, dhuaan=.12, dhoop=0., jugnu=26, halo=.45),
   radha=dict(x=1400, s=.93, bot=1130, d=3.0, key=(-.55, -.25, .75), kc=(1.60, .92, .48), kg=1.9, tej=1.25, rim=1.6)),
 chulha_raat=dict(_A, ujala=1.2, jhonke=[(3., .5, .9), (6.4, .6, 1.)], push=.5, slide=.35, dhund=(.004, 6., .8, .2, .2), kiran=0., bloom=.55, sat=1.06, con=1.04, warm=(1., 1., 1.), lau=dict(diye=1., chulha=1., aag=1.05, aag_tej=.42, aag_ghana=.95, dhuaan=.16, dhoop=0., jugnu=16, halo=.45),
   radha=dict(x=1455, s=.93, bot=1130, d=2.7, key=(-.6, -.15, .72), kc=(1.60, .92, .48), kg=.95, tej=.86, rim=1.3)))
KRAM = ['dhoop', 'aandhi', 'baarish', 'kohra', 'barf']
