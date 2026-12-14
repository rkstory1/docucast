# film.py: the opening of "How One Assassination Sparked World War I" (Sarajevo, 28 June 1914). 27 shots, one line each.
# Run by plan.py (never alone):  python3 plan.py && node remotion/dump-shots.mjs

# ---- guards for the whole film ------------------------------------------------------------------------------------------
SARAJEVO = ("a bright sunny Sunday morning in Sarajevo in June 1914: the stone embankment road along the shallow Miljacka river, "
            "old Ottoman and Austro-Hungarian stone buildings, a slender minaret far behind, crowds in dark suits and long summer dresses and hats, "
            "men in red fezzes and flat caps, a few policemen in dark uniforms, small yellow and black flags")
def ERA(p):
    base = ("the year is 1914, period clothes and tools only, no modern objects, no wristwatches, no plastic, no modern cars, no phones, no power lines, "
            "no street signs")
    if any(w in p for w in ('Sarajevo', 'river road', 'embankment', 'Latin Bridge', 'motorcade')): base += ". The setting: " + SARAJEVO
    return base
OBJ = ("The open touring car is a dark 1910 Graf and Stift double phaeton: low folding windscreen, two large round brass headlamps, thin spoked "
       "wooden wheels, the canvas roof folded down in a stack behind the rear seat so the passengers sit in the open, no door roof, no text on it")
OBJ_WORDS = ('car', 'motorcade', 'driver')
CLEAN += ' ' + OBJ + '.'
CLEAN += ' No graphic injury, no blood. A respectful, serious historical painting, not a poster.'

# ---- the people: one sentence each, the same words every time ----------------------------------------------------------
FF = ("Archduke Franz Ferdinand, a stout broad-shouldered man of 50 with short cropped gray-brown hair, a heavy jaw, pale serious eyes and a large thick "
      "upturned gray-brown mustache, in a sky-blue cavalry general's tunic with a high collar, gold braid and three stars on the collar, "
      "and a helmet crowned with a tall plume of green feathers")
SO = ("Sophie, Duchess of Hohenberg, a slim elegant woman of 46 with dark hair pinned up, a soft oval face and calm gray eyes, in a long white "
      "summer dress with a red sash at the waist and a very large white hat with a veil")
PR = ("Gavrilo Princip, a thin pale young man of 19 with a narrow serious face, hollow cheeks, deep-set gray eyes and thick dark brown hair brushed back, "
      "in a plain worn dark suit with a white collar and a dark tie, no hat")
FFA = "the SAME man as in the attached picture of Franz Ferdinand (stout, short cropped gray-brown hair, large thick upturned mustache), in his sky-blue general's tunic and green-plumed helmet"
SOA = "the SAME woman as in the attached picture of Sophie (slim, dark hair, long white dress with a red sash, very large white hat with a veil)"
PRA = "the SAME young man as in the attached picture of Princip (thin, pale, narrow face, thick dark brown hair, plain dark suit, no hat)"
THROWER = "a lean young man of 19 with a round face and a gray flat cap, in a gray jacket, standing in the crowd on the river road (a different person from Princip)"
GOV = ("General Oskar Potiorek, governor of Bosnia, a lean stern man of 61 with a thin face, a white mustache and white sideburns, in a dark-blue "
       "general's tunic with gold braid and a peaked cap with a small plume (a different person from the archduke)")
DRIVER = "the driver, a man of 40 in a long dust coat and a leather cap with goggles pushed up on it, a thick brown mustache, hands on a large thin steering wheel"
COUNT = "Count Harrach, a tall man of 45 with a thin dark mustache in a plain dark-blue officer's uniform, standing on the car's running board"

# ---- 01 the hook ---------------------------------------------------------------------------------------------------------------
S('hook face', 1, 'this', 'This man has less than two hours to live.', 'ff-face',
  f"Close-up from the chest up, the face large and in the CENTER, looking straight into the camera with a grave, tired look: {FF}. He sits in the open rear seat of a dark touring car on a "
  f"sunny street in Sarajevo, blurred crowds and flags far behind but sharp. Warm morning light.", key='hours', fy=.18)
S('sarajevo morning', 1, 'it', 'It is a bright Sunday morning in Sarajevo, the twenty eighth of June, nineteen fourteen,', 'sarajevo',
  "A wide view of the Appel Quay road along the Miljacka river in Sarajevo: crowds line both sides, women with parasols, men in fezzes, children on the shoulders of men, "
  "small yellow and black flags, policemen standing apart, three early open touring cars are far away. Bright sunshine, people in the foreground facing the road with happy faces.",
  key='sarajevo', tag=tagi('Sarajevo, 1914', 'sarajevo', 960, 905, 100), fy=.1)
S('rides', 1, 'and', 'and he rides in an open car with his wife beside him.', 'couple-car',
  f"A medium shot of the open touring car moving slowly along the river road, with {FFA} and {SOA} sitting side by side in the rear seat, both looking out at the cheering crowd, the "
  f"archduke stiff and upright and she gently smiling. A man in a uniform sits facing them on the fold-down seat in front. Crowd on both sides.", key='open', fy=.12)
S('both dead', 1, 'by', 'By noon, they will both be dead,', 'couple-faces',
  f"A close two-shot from the chest up, their faces large and sharp: {FF} and {SO} side by side in the open car, both looking straight into the camera with calm, serious, slightly worried faces, "
  f"the crowd and the river road blurred only slightly behind them. Not smiling.", key='dead', fy=.2)
S('europe at war', 1, 'and', 'and within six weeks, most of Europe will be at war.', 'war-crowd',
  "August 1914 in a big European city street: a tall column of soldiers in field-gray uniforms and spiked helmets marches toward the camera between cheering crowds, women throwing flowers, men waving hats, "
  "flags of several nations on the buildings, a young soldier in the front row large in the frame laughing and holding a rifle with a flower in the barrel. Bright light.", key='war', fy=.1)
S('his name', 1, 'his', 'His name is Franz Ferdinand.', 'ff-name',
  f"A half-length portrait: {FFA} stands upright beside the open touring car on the river road in Sarajevo, hands behind his back, looking calmly into the camera, large in the frame, crowds behind him sharp and bright.",
  key='ferdinand', tag=tagi('Franz Ferdinand', 'ferdinand', 960, 905, 100), fy=.15)

# ---- 02 the world -----------------------------------------------------------------------------------------------------------
S('next in line', 2, 'he', 'He is next in line to the throne of Austria-Hungary,', 'palace',
  f"{FFA}, a half-length view from the side, stands on a grand balcony of a Vienna palace in 1914, looking out over a sunny courtyard where soldiers in white and sky-blue uniforms stand in rows; "
  f"yellow and black imperial flags; stone statues; warm bright light.", key='throne', fy=.12)
S('empire rules bosnia', 2, 'an', 'an empire that rules Bosnia.', 'officers',
  "A busy sunny square in Sarajevo in 1914: a column of Austro-Hungarian soldiers in light-blue-gray uniforms marches across it past townspeople in red fezzes and long coats, "
  "an officer on a horse at the front with a feathered hat, a mosque and a slender minaret behind, market stalls, bright blue sky.", key='bosnia', fy=.2)
S('treaties', 2, 'and', 'And across Europe, the great powers are tied together by treaties,', 'treaty',
  "A grand hall in 1914 where five diplomats of different nations in formal black coats and sashes stand shoulder to shoulder around a long table and sign papers with pens, each wearing a different "
  "national uniform detail (a British gentleman in a frock coat, a French officer with red trousers, a Russian general with a gold epaulette, a German officer in a spiked helmet, an Austrian officer in sky blue). "
  "Faces large and clear, bright window light.", key='treaties', fy=.15)
S('pulled in', 2, 'so', 'so if one goes to war, the rest are pulled in after it.', 'rope',
  "A symbolic painted scene in a bright open field in 1914: five soldiers in the different uniforms of five nations (British khaki, French red trousers and blue coat, Russian long gray coat, German field gray, "
  "Austrian sky blue) walk in a line, tied one to the next by one thick rope around their waists, the first soldier striding forward and the others dragged behind him, struggling with alarmed faces. Bright cinematic light.",
  key='pulled', fy=.15)

# ---- 03 the plot -------------------------------------------------------------------------------------------------------------
S('along the river', 3, 'but', 'But along the river, six young men are waiting for his car,', 'waiting',
  f"The Appel Quay along the Miljacka river in Sarajevo seen from the road: in the cheering crowd six young men in ordinary dark suits and caps stand at intervals along the embankment, each alone and tense, "
  f"watching the road, while the people around them are happy. One of them, {THROWER}, is large in the foreground looking down the road. Bright sunshine.", key='waiting', fy=.12)
S('hidden in coats', 3, 'with', 'with bombs and pistols hidden in their coats.', 'waiting', None, key='pistols', fy=.2, z=(1.0, 1.3))

S('bosnian serbs', 3, 'they', 'They are Bosnian Serbs who want Bosnia free of the empire,', 'cafe',
  "A small Sarajevo cafe in 1914 in daylight: six poor young men in worn suits and caps sit crowded around a small table with cups of coffee, leaning together and talking in low, fierce voices, "
  "one of them (a thin pale young man of 19) staring straight ahead, an old oil lamp on the table, window light on the faces, a bright street behind the glass.", key='free', fy=.15)
S('princip', 3, 'and', 'and the youngest is a nineteen year old named Gavrilo Princip.', 'princip-face',
  f"Close-up from the chest up, the face large and in the CENTER, looking straight into the camera with a quiet, hard, serious look: {PR}. Behind him the sunny crowd on the river road in Sarajevo, sharp.",
  key='youngest', tag=tagi('Gavrilo Princip, 19', 'gavrilo', 960, 905, 90), fy=.18)

# ---- 04 the bomb -------------------------------------------------------------------------------------------------------------
S('throws', 4, 'at', 'At about a quarter past ten, the first of them throws a bomb.', 'sarajevo', None, key='bomb', fy=.15, z=(1.15, 1.55))

S('bounces', 4, 'it', "It bounces off the folded roof of the archduke's car,", 'bounce',
  f"A close view of the rear of the open touring car in 1914: the folded canvas roof stacked behind the seat in the foreground: {FFA} and {SOA} sitting just in front of the roof, "
  f"turning their heads sharply to look back over their shoulders in alarm. Sharp, bright. A historical painting of a famous event, no violence shown.", key='folded', fy=.15)
S('explodes', 4, 'and', 'and explodes behind it.', 'explosion',
  "A wide view of a sunny river road in Sarajevo in 1914 with a big cloud of gray smoke and dust rising behind a dark open touring car, bits of gravel in the air, "
  "people in the crowd stepping back with startled faces, an officer in the car turning to look back. Bright daylight, everything sharp. A calm historical painting, nobody visibly hurt.", key='explodes', fy=.2)

S('unhurt', 4, 'about', 'About twenty people are hurt, but he and his wife are not.', 'unhurt',
  f"A medium shot of the open touring car stopped on the river road with gray smoke drifting behind it: {FFA} sits upright and furious with his jaw set, and {SOA} beside him holds her hat and looks pale but unhurt; "
  f"{COUNT}, leans on the running board beside them. Wounded people and a shaken crowd blurred behind. Bright light.", key='hurt', fy=.12)

# ---- 05 the wrong turn ---------------------------------------------------------------------------------------------------------
S('hospital', 5, 'afterward', 'Afterward, the archduke decides to visit the wounded in the hospital.', 'town-hall',
  f"On the steps of the Sarajevo town hall in the bright morning: {FFA} stands looking sternly at {GOV}, who listens with his hands behind his back; behind them, officers and city officials in dark coats and red fezzes watch tensely; "
  f"a doorway with colorful Moorish arches. The two men are large in the frame, faces clear.", key='wounded', fy=.12)
S('changes route', 5, 'the', 'The governor changes the route, but nobody tells the driver,', 'route',
  f"A close view beside a stopped open touring car on a sunny street in 1914: {GOV}, stands beside the car talking calmly with an officer; in the foreground {DRIVER}, looks attentively at them; "
  f"{FFA} and {SOA} sit in the rear seat behind. Faces large and sharp, a calm historical painting.", key='route', fy=.12)
S('narrow street', 5, 'so', 'so he takes the old turn into a narrow street,', 'turn',
  "A high wide view of an old city street on a sunny morning in 1914: a dark open touring car with passengers in sky blue and white turns slowly at a corner into a narrow cobbled side street beside an old stone arched bridge over a shallow river; "
  "people on the pavements watch it pass, small yellow and black flags on the houses. Sharp bright light, a calm historical painting.", key='narrow', fy=.2)

S('latin bridge', 5, 'and', 'and stops at the corner by the Latin Bridge.', 'turn', None, key='bridge', tag=tagi('Latin Bridge', 'latin', 960, 905, 100), fy=.15)

S('stands', 6, 'and', 'And a few steps away, outside a small shop, stands Gavrilo Princip.', 'shop',
  f"{PRA}, stands alone on the pavement outside a small delicatessen shop with a wide window in Sarajevo in 1914, one hand in his jacket, his gaze fixed on something just beyond the camera, "
  f"large in the frame, a parked open touring car seen small and sharp over his shoulder on the narrow street. Bright daylight, a calm historical painting.", key='shop', fy=.18)
S('fires', 6, 'he', 'He steps forward and fires twice.', 'shop', None, key='fires', fy=.2, z=(1.0, 1.28))

S('bullets', 6, 'one', 'One bullet hits the archduke in the neck, the other hits his wife.', 'hit',
  f"A close shot inside the open touring car: {FFA} sits rigid with a stunned face, and {SOA} leans gently against his shoulder, her large hat tilted; "
  f"both faces large, no blood visible. Bright daylight, a calm historical painting.", key='neck', fy=.15)
S('stay alive', 6, 'a', "A count hears him say, Sophie, don't die. Stay alive for the children.", 'plead',
  f"{FFA} holds {SOA} up in the back seat of the open touring car, his face close to hers and full of fear and tenderness, speaking to her; {COUNT}, leans in from the running board with a horrified face, "
  f"listening. Faces large and clear, bright light, no blood.", key='children', fy=.15)
S('both gone', 6, 'within', 'Within the hour, they are both gone.', 'empty-car',
  "The dark open touring car stands empty and silent on the narrow cobbled street by the old stone bridge in Sarajevo, its two rear seats empty; a crowd stands around it in total stillness, men holding their "
  "hats in their hands, an officer with his head bowed, soft bright late-morning light. Wide, calm, sad.", key='gone', fy=.2, people=True)
