# Candidate report (2026-10-15 17:43, 63 min)

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it190 | 0.646 | 30/48 | 11/24 | 21/24 |
| 2 | ppo2_it060 | 0.615 | 28/48 | 10/24 | 21/24 |
| 3 | ppo2_it200 | 0.604 | 28/48 | 10/24 | 20/24 |
| 4 | ppo2_it210 | 0.594 | 27/48 | 10/24 | 20/24 |
| 5 | ppo2_it020 | 0.573 | 20/48 | 17/24 | 18/24 |
| 6 | w_dg2_64 | 0.531 | 20/48 | 10/24 | 21/24 |

League table (row beat column):

```
league after 1562s (row beat column / rounds played between them)
            ppo2_it0 ppo2_it0 w_dg2_64 ppo2_it1 ppo2_it2 ppo2_it2 teacher    total
ppo2_it020    -       4/8      4/8      3/8      2/8      3/8      4/8       20/48 (42%)
ppo2_it060   4/8       -       6/8      5/8      5/8      2/8      6/8       28/48 (58%)
w_dg2_64     4/8      2/8       -       0/8      5/8      4/8      5/8       20/48 (42%)
ppo2_it190   5/8      3/8      8/8       -       3/8      5/8      6/8       30/48 (62%)
ppo2_it200   6/8      3/8      3/8      5/8       -       4/8      7/8       28/48 (58%)
ppo2_it210   5/8      4/8      4/8      3/8      4/8       -       7/8       27/48 (56%)
teacher      4/8      2/8      3/8      2/8      1/8      1/8       -        13/48 (27%)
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

Gauntlets for models/ppo2_it190.py:
```
vs CPU Ryu      0/2   hp 0 - 168   0 - 104
vs CPU E.Honda  2/2   hp 60 -   0   35 -   0
vs CPU Blanka   1/2   hp 106 -  49   0 -   0
vs CPU Guile    2/2   hp 131 -  84   161 -  18
vs CPU Ken      1/2   hp 0 -  34   80 -   0
vs CPU Chun-Li  0/2   hp 0 -  65   0 -  65
vs CPU Zangief  0/2   hp 0 -  87   0 -  84
vs CPU Dhalsim  2/2   hp 102 -  65   94 -  56
vs CPU M.Bison  0/2   hp 0 -  56   0 - 176
vs CPU Sagat    1/2   hp 60 -  81   148 -   0
vs CPU Balrog   2/2   hp 48 -   0   48 -   0
vs CPU Vega     0/2   hp 42 -  64   0 - 104
total 11/24
---
vs CPU Ryu      2/2   hp 95 -   0   98 -   0
vs CPU E.Honda  2/2   hp 110 -   0   165 -   0
vs CPU Blanka   2/2   hp 144 -   0   140 -   0
vs CPU Guile    2/2   hp 93 -   0   116 -   0
vs CPU Ken      2/2   hp 79 -   0   114 -   0
vs CPU Chun-Li  2/2   hp 48 -  37   83 -   0
vs CPU Zangief  2/2   hp 138 -   0   176 -   0
vs CPU Dhalsim  2/2   hp 107 -  14   97 -   0
vs CPU M.Bison  0/2   hp 0 -   0   0 -  59
vs CPU Sagat    1/2   hp 8 - 122   59 -  55
vs CPU Balrog   2/2   hp 96 -   0   96 -   0
vs CPU Vega     2/2   hp 23 -   0   176 -   0
total 21/24
```

Gauntlets for models/ppo2_it200.py:
```
vs CPU Ryu      1/2   hp 0 - 110   69 -  60
vs CPU E.Honda  2/2   hp 88 -   0   106 -  26
vs CPU Blanka   0/2   hp 0 - 130   0 - 160
vs CPU Guile    0/2   hp 0 - 123   44 -  79
vs CPU Ken      0/2   hp 0 -  53   0 -  91
vs CPU Chun-Li  2/2   hp 57 -  34   57 -  34
vs CPU Zangief  0/2   hp 0 - 102   0 - 106
vs CPU Dhalsim  1/2   hp 176 -   0   0 -  73
vs CPU M.Bison  0/2   hp 0 - 146   0 -  63
vs CPU Sagat    0/2   hp 0 -  85   0 - 104
vs CPU Balrog   2/2   hp 96 -   0   96 -   0
vs CPU Vega     2/2   hp 127 -  27   100 -   4
total 10/24
---
vs CPU Ryu      1/2   hp 83 -  13   1 -  62
vs CPU E.Honda  2/2   hp 114 -   0   68 -   0
vs CPU Blanka   2/2   hp 114 -   0   128 -   0
vs CPU Guile    2/2   hp 98 -   0   161 -   0
vs CPU Ken      2/2   hp 47 -   0   149 -   0
vs CPU Chun-Li  2/2   hp 45 -   0   106 -  23
vs CPU Zangief  2/2   hp 42 -   0   139 -   0
vs CPU Dhalsim  2/2   hp 161 -   0   122 -   0
vs CPU M.Bison  1/2   hp 89 -   0   0 -  64
vs CPU Sagat    0/2   hp 0 -  36   30 -  32
vs CPU Balrog   2/2   hp 131 -   0   131 -   0
vs CPU Vega     2/2   hp 169 -   0   136 -   0
total 20/24
```

Gauntlets for models/ppo2_it210.py:
```
vs CPU Ryu      0/2   hp 4 -  63   0 - 157
vs CPU E.Honda  2/2   hp 40 -  15   132 -   0
vs CPU Blanka   1/2   hp 148 -   0   0 - 118
vs CPU Guile    2/2   hp 90 -  45   59 -  40
vs CPU Ken      1/2   hp 0 -  90   64 -   0
vs CPU Chun-Li  0/2   hp 43 -  44   43 -  44
vs CPU Zangief  0/2   hp 0 -  43   0 - 141
vs CPU Dhalsim  1/2   hp 0 - 176   86 -  42
vs CPU M.Bison  0/2   hp 0 -  85   0 - 133
vs CPU Sagat    0/2   hp 13 -  43   0 -  68
vs CPU Balrog   2/2   hp 93 -   0   93 -   0
vs CPU Vega     1/2   hp 85 -   0   24 -  42
total 10/24
---
vs CPU Ryu      2/2   hp 171 -   0   176 -   0
vs CPU E.Honda  2/2   hp 100 -   0   97 -   0
vs CPU Blanka   2/2   hp 75 -   0   63 -   0
vs CPU Guile    2/2   hp 131 -  15   59 -   0
vs CPU Ken      2/2   hp 80 -   0   161 -   0
vs CPU Chun-Li  2/2   hp 84 -   0   111 -  12
vs CPU Zangief  2/2   hp 176 -   0   176 -   0
vs CPU Dhalsim  2/2   hp 159 -   0   73 -   0
vs CPU M.Bison  0/2   hp 0 -  31   0 - 101
vs CPU Sagat    0/2   hp 0 - 126   21 -  29
vs CPU Balrog   2/2   hp 158 -   0   158 -   0
vs CPU Vega     2/2   hp 122 -   0   125 -  11
total 20/24
```
