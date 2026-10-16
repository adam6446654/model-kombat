# Candidate report (2026-10-16 03:33, 90 min)

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it610 | 0.669 | 39/64 | 11/24 | 24/24 |
| 2 | ppo2_it290 | 0.661 | 42/64 | 11/24 | 21/24 |
| 3 | ppo2_it590 | 0.643 | 41/64 | 10/24 | 21/24 |
| 4 | ppo2_it390 | 0.628 | 39/64 | 9/24 | 22/24 |
| 5 | ppo2_it600 | 0.617 | 39/64 | 9/24 | 21/24 |
| 6 | ppo2_it060 | 0.573 | 32/64 | 10/24 | 21/24 |
| 7 | ppo2_it020 | 0.529 | 21/64 | 17/24 | 18/24 |
| 8 | w_dg2_64 | 0.448 | 16/64 | 10/24 | 21/24 |

League table (row beat column):

```
league after 2588s (row beat column / rounds played between them)
            ppo2_it0 ppo2_it0 w_dg2_64 ppo2_it5 ppo2_it6 ppo2_it6 ppo2_it2 ppo2_it3 teacher    total
ppo2_it020    -       4/8      4/8      2/8      2/8      2/8      0/8      1/8      6/8       21/64 (33%)
ppo2_it060   4/8       -       6/8      2/8      5/8      1/8      3/8      4/8      7/8       32/64 (50%)
w_dg2_64     4/8      2/8       -       0/8      1/8      4/8      0/8      0/8      5/8       16/64 (25%)
ppo2_it590   6/8      5/8      8/8       -       3/8      3/8      4/8      5/8      7/8       41/64 (64%)
ppo2_it600   6/8      3/8      7/8      5/8       -       3/8      4/8      5/8      6/8       39/64 (61%)
ppo2_it610   6/8      5/8      4/8      5/8      4/8       -       4/8      3/8      8/8       39/64 (61%)
ppo2_it290   6/8      5/8      8/8      4/8      4/8      4/8       -       5/8      6/8       42/64 (66%)
ppo2_it390   7/8      4/8      8/8      3/8      3/8      5/8      3/8       -       6/8       39/64 (61%)
teacher      2/8      1/8      3/8      1/8      2/8      0/8      2/8      2/8       -        13/64 (20%)
```

Gauntlets for models/ppo2_it020.py:
```
vs CPU Ryu      0/2   hp 0 -  91   0 - 112
vs CPU E.Honda  2/2   hp 60 -   3   69 -   8
vs CPU Blanka   2/2   hp 101 -   0   36 -  25
vs CPU Guile    1/2   hp 83 - 110   114 -  56
vs CPU Ken      2/2   hp 97 -   0   10 -   0
vs CPU Chun-Li  2/2   hp 42 -   5   42 -   5
vs CPU Zangief  0/2   hp 0 -  87   0 -  48
vs CPU Dhalsim  2/2   hp 117 -  41   48 -  16
vs CPU M.Bison  1/2   hp 20 -   0   0 - 159
vs CPU Sagat    1/2   hp 0 - 102   69 -  21
vs CPU Balrog   2/2   hp 114 -   0   114 -   0
vs CPU Vega     2/2   hp 115 -   0   25 -  17
total 17/24
---
vs CPU Ryu      2/2   hp 92 -   0   138 -   0
vs CPU E.Honda  2/2   hp 121 -   0   144 -   0
vs CPU Blanka   2/2   hp 100 -   0   104 -   0
vs CPU Guile    2/2   hp 96 -   0   161 -   0
vs CPU Ken      1/2   hp 0 -  17   33 -   9
vs CPU Chun-Li  2/2   hp 127 -   0   28 -  20
vs CPU Zangief  2/2   hp 131 -   0   111 -   0
vs CPU Dhalsim  1/2   hp 126 -   0   12 -  12
vs CPU M.Bison  0/2   hp 0 -   0   0 -  37
vs CPU Sagat    2/2   hp 72 -  24   52 -   1
vs CPU Balrog   0/2   hp 0 -   8   0 -   8
vs CPU Vega     2/2   hp 112 -   0   146 -   0
total 18/24
```

Gauntlets for models/ppo2_it060.py:
```
vs CPU Ryu      0/2   hp 55 - 101   10 - 125
vs CPU E.Honda  1/2   hp 0 - 117   32 -  27
vs CPU Blanka   1/2   hp 118 -  14   0 - 104
vs CPU Guile    1/2   hp 121 -  93   11 - 116
vs CPU Ken      1/2   hp 0 - 108   140 -   0
vs CPU Chun-Li  0/2   hp 0 -  21   0 -  21
vs CPU Zangief  0/2   hp 0 -  98   0 -  59
vs CPU Dhalsim  2/2   hp 115 -  53   71 -  14
vs CPU M.Bison  0/2   hp 0 -  74   0 - 144
vs CPU Sagat    0/2   hp 28 -  43   0 -  80
vs CPU Balrog   2/2   hp 83 -   0   83 -   0
vs CPU Vega     2/2   hp 109 -  21   25 -   2
total 10/24
---
vs CPU Ryu      2/2   hp 161 -   0   166 -   0
vs CPU E.Honda  2/2   hp 153 -   0   176 -   0
vs CPU Blanka   2/2   hp 83 -   0   134 -   0
vs CPU Guile    2/2   hp 156 -   0   43 -  26
vs CPU Ken      2/2   hp 5 -   0   146 -   2
vs CPU Chun-Li  2/2   hp 51 -   0   93 -  45
vs CPU Zangief  2/2   hp 176 -   0   131 -   0
vs CPU Dhalsim  2/2   hp 97 -   0   26 -   0
vs CPU M.Bison  0/2   hp 0 -   4   0 - 114
vs CPU Sagat    1/2   hp 14 -  24   104 -   0
vs CPU Balrog   2/2   hp 128 -   0   128 -   0
vs CPU Vega     2/2   hp 48 -  39   102 -   1
total 21/24
```

Gauntlets for models/w_dg2_64.py:
```
vs CPU Ryu      0/2   hp 0 - 172   0 - 176
vs CPU E.Honda  2/2   hp 20 -   0   4 -   0
vs CPU Blanka   1/2   hp 50 -   0   0 -  36
vs CPU Guile    2/2   hp 78 -  37   121 - 120
vs CPU Ken      1/2   hp 9 -   0   0 -  26
vs CPU Chun-Li  0/2   hp 0 - 116   0 - 116
vs CPU Zangief  0/2   hp 0 - 111   0 - 125
vs CPU Dhalsim  1/2   hp 113 -   0   0 -  12
vs CPU M.Bison  0/2   hp 0 - 166   0 -  65
vs CPU Sagat    0/2   hp 0 -  85   29 -  55
vs CPU Balrog   2/2   hp 89 -   0   89 -   0
vs CPU Vega     1/2   hp 98 -  57   0 -  85
total 10/24
---
vs CPU Ryu      1/2   hp 0 - 107   144 -   0
vs CPU E.Honda  2/2   hp 148 -   0   67 -   0
vs CPU Blanka   2/2   hp 98 -   0   176 -   0
vs CPU Guile    2/2   hp 93 -   5   145 -   0
vs CPU Ken      1/2   hp 0 -  42   154 -   0
vs CPU Chun-Li  2/2   hp 66 -   5   42 -  17
vs CPU Zangief  2/2   hp 176 -   0   148 -   0
vs CPU Dhalsim  2/2   hp 124 -   0   23 -   0
vs CPU M.Bison  1/2   hp 74 -   0   0 -  15
vs CPU Sagat    2/2   hp 133 -   0   103 -   2
vs CPU Balrog   2/2   hp 136 -   0   136 -   0
vs CPU Vega     2/2   hp 45 -   3   138 -   0
total 21/24
```

Gauntlets for models/ppo2_it590.py:
```
vs CPU Ryu      0/2   hp 0 - 101   0 -  96
vs CPU E.Honda  1/2   hp 92 -  37   0 -   8
vs CPU Blanka   2/2   hp 128 -   0   37 -   0
vs CPU Guile    1/2   hp 15 -  82   100 -  25
vs CPU Ken      2/2   hp 89 -   0   110 -   0
vs CPU Chun-Li  0/2   hp 1 -  11   1 -  11
vs CPU Zangief  0/2   hp 0 -  79   0 -  58
vs CPU Dhalsim  1/2   hp 35 -  61   114 -  29
vs CPU M.Bison  0/2   hp 0 - 106   0 - 167
vs CPU Sagat    1/2   hp 78 -  77   0 -  91
vs CPU Balrog   2/2   hp 22 -   0   22 -   0
vs CPU Vega     0/2   hp 17 -  30   40 -  67
total 10/24
---
vs CPU Ryu      2/2   hp 166 -   0   59 -   0
vs CPU E.Honda  2/2   hp 149 -   0   92 -   0
vs CPU Blanka   2/2   hp 150 -   0   151 -   0
vs CPU Guile    2/2   hp 161 -   0   135 -   7
vs CPU Ken      2/2   hp 114 -   0   143 -   0
vs CPU Chun-Li  1/2   hp 29 -  31   94 -   0
vs CPU Zangief  2/2   hp 176 -   0   138 -   0
vs CPU Dhalsim  2/2   hp 141 -   0   142 -   0
vs CPU M.Bison  0/2   hp 0 -  32   0 - 151
vs CPU Sagat    2/2   hp 139 -   0   122 -   8
vs CPU Balrog   2/2   hp 136 -   0   136 -   0
vs CPU Vega     2/2   hp 169 -   0   88 -  21
total 21/24
```

Gauntlets for models/ppo2_it600.py:
```
vs CPU Ryu      0/2   hp 43 -  58   0 - 107
vs CPU E.Honda  1/2   hp 104 -   0   0 -  87
vs CPU Blanka   1/2   hp 0 - 132   88 -   0
vs CPU Guile    1/2   hp 121 -  32   0 - 103
vs CPU Ken      1/2   hp 0 -  79   65 -   0
vs CPU Chun-Li  2/2   hp 117 -  60   117 -  60
vs CPU Zangief  0/2   hp 0 -  75   0 - 140
vs CPU Dhalsim  1/2   hp 113 -   0   8 -  44
vs CPU M.Bison  0/2   hp 0 - 135   0 -  63
vs CPU Sagat    0/2   hp 0 -  57   0 - 109
vs CPU Balrog   2/2   hp 67 -   0   67 -   0
vs CPU Vega     0/2   hp 0 -  56   13 -  65
total 9/24
---
vs CPU Ryu      2/2   hp 59 -   1   81 -   0
vs CPU E.Honda  2/2   hp 168 -   0   118 -   0
vs CPU Blanka   2/2   hp 144 -   0   61 -   0
vs CPU Guile    2/2   hp 122 -  20   171 -   0
vs CPU Ken      2/2   hp 34 -   0   111 -   0
vs CPU Chun-Li  1/2   hp 0 -  56   93 -   6
vs CPU Zangief  2/2   hp 176 -   0   149 -   0
vs CPU Dhalsim  2/2   hp 101 -   0   83 -   0
vs CPU M.Bison  0/2   hp 0 -   0   0 - 101
vs CPU Sagat    2/2   hp 84 -   0   137 -   1
vs CPU Balrog   2/2   hp 131 -   0   131 -   0
vs CPU Vega     2/2   hp 9 -   0   121 -   6
total 21/24
```

Gauntlets for models/ppo2_it610.py:
```
vs CPU Ryu      0/2   hp 18 -  47   0 - 176
vs CPU E.Honda  2/2   hp 150 -   2   98 -   4
vs CPU Blanka   1/2   hp 50 -   0   0 -  53
vs CPU Guile    0/2   hp 0 -  79   0 - 110
vs CPU Ken      2/2   hp 92 -   0   122 -   0
vs CPU Chun-Li  2/2   hp 100 -   0   100 -   0
vs CPU Zangief  0/2   hp 0 -  16   0 - 123
vs CPU Dhalsim  1/2   hp 0 -  29   64 -   0
vs CPU M.Bison  0/2   hp 0 -  75   0 - 118
vs CPU Sagat    0/2   hp 0 -  50   42 -  66
vs CPU Balrog   2/2   hp 139 -   0   139 -   0
vs CPU Vega     1/2   hp 60 -  40   0 -  53
total 11/24
---
vs CPU Ryu      2/2   hp 149 -   0   55 -   0
vs CPU E.Honda  2/2   hp 157 -   0   46 -   0
vs CPU Blanka   2/2   hp 130 -   0   176 -   0
vs CPU Guile    2/2   hp 141 -   0   141 -   0
vs CPU Ken      2/2   hp 74 -   0   101 -   0
vs CPU Chun-Li  2/2   hp 40 -  11   91 -   0
vs CPU Zangief  2/2   hp 148 -   0   149 -   0
vs CPU Dhalsim  2/2   hp 110 -   0   99 -   0
vs CPU M.Bison  2/2   hp 33 -   0   8 -   0
vs CPU Sagat    2/2   hp 96 -  68   73 -   0
vs CPU Balrog   2/2   hp 141 -   0   141 -   0
vs CPU Vega     2/2   hp 28 -   1   166 -   0
total 24/24
```

Gauntlets for models/ppo2_it290.py:
```
vs CPU Ryu      0/2   hp 0 - 135   0 - 158
vs CPU E.Honda  2/2   hp 76 -   5   113 -   0
vs CPU Blanka   0/2   hp 0 -  69   0 -  75
vs CPU Guile    1/2   hp 79 -  59   58 -  87
vs CPU Ken      2/2   hp 86 -   0   2 -   0
vs CPU Chun-Li  0/2   hp 17 -  50   17 -  50
vs CPU Zangief  0/2   hp 0 -  68   0 -  89
vs CPU Dhalsim  1/2   hp 72 -   2   11 -  23
vs CPU M.Bison  0/2   hp 0 - 103   0 -  66
vs CPU Sagat    1/2   hp 101 -  54   0 -  74
vs CPU Balrog   2/2   hp 144 -   0   144 -   0
vs CPU Vega     2/2   hp 131 -   0   100 -  24
total 11/24
---
vs CPU Ryu      2/2   hp 82 -   0   109 -  11
vs CPU E.Honda  2/2   hp 61 -   0   110 -   0
vs CPU Blanka   2/2   hp 86 -   0   124 -   0
vs CPU Guile    2/2   hp 156 -  53   91 -   0
vs CPU Ken      2/2   hp 70 -   0   113 -   0
vs CPU Chun-Li  2/2   hp 31 -  23   156 -   0
vs CPU Zangief  2/2   hp 87 -   0   132 -   0
vs CPU Dhalsim  2/2   hp 64 -   5   176 -   0
vs CPU M.Bison  0/2   hp 0 -  75   0 - 126
vs CPU Sagat    1/2   hp 0 -   4   107 -  23
vs CPU Balrog   2/2   hp 105 -   0   105 -   0
vs CPU Vega     2/2   hp 105 -   7   109 -   0
total 21/24
```

Gauntlets for models/ppo2_it390.py:
```
vs CPU Ryu      0/2   hp 47 -  49   0 -  89
vs CPU E.Honda  1/2   hp 0 -  35   39 -   0
vs CPU Blanka   1/2   hp 113 -  35   0 -  29
vs CPU Guile    1/2   hp 0 -  57   83 -  58
vs CPU Ken      1/2   hp 0 -  50   48 -   0
vs CPU Chun-Li  0/2   hp 42 -  83   42 -  83
vs CPU Zangief  0/2   hp 0 -  97   0 -  85
vs CPU Dhalsim  0/2   hp 13 -  36   3 -   3
vs CPU M.Bison  0/2   hp 0 - 108   0 - 129
vs CPU Sagat    2/2   hp 150 -  21   5 -   4
vs CPU Balrog   2/2   hp 73 -   0   73 -   0
vs CPU Vega     1/2   hp 84 -  99   71 -   3
total 9/24
---
vs CPU Ryu      2/2   hp 101 -   0   11 -   8
vs CPU E.Honda  2/2   hp 92 -   0   105 -   0
vs CPU Blanka   2/2   hp 171 -   0   168 -   0
vs CPU Guile    2/2   hp 147 -   0   151 -   3
vs CPU Ken      2/2   hp 119 -   0   171 -   0
vs CPU Chun-Li  2/2   hp 96 -   2   136 -   0
vs CPU Zangief  2/2   hp 93 -   0   176 -   0
vs CPU Dhalsim  2/2   hp 99 -   0   176 -   0
vs CPU M.Bison  0/2   hp 0 - 115   0 - 143
vs CPU Sagat    2/2   hp 122 -   0   37 -   2
vs CPU Balrog   2/2   hp 79 -   0   79 -   0
vs CPU Vega     2/2   hp 77 -   0   58 -  25
total 22/24
```
