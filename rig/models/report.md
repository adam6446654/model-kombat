# Candidate report (2026-10-16 05:53, 89 min)

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it610 | 0.724 | 46/64 | 11/24 | 24/24 |
| 2 | ppo2_it710 | 0.698 | 40/64 | 16/24 | 21/24 |
| 3 | ppo2_it290 | 0.685 | 45/64 | 11/24 | 21/24 |
| 4 | ppo2_it690 | 0.612 | 33/64 | 12/24 | 22/24 |
| 5 | ppo2_it700 | 0.576 | 35/64 | 11/24 | 18/24 |
| 6 | ppo2_it060 | 0.565 | 31/64 | 10/24 | 21/24 |
| 7 | ppo2_it020 | 0.536 | 22/64 | 17/24 | 18/24 |
| 8 | w_dg2_64 | 0.464 | 18/64 | 10/24 | 21/24 |

League table (row beat column):

```
league after 2516s (row beat column / rounds played between them)
            ppo2_it0 ppo2_it0 w_dg2_64 ppo2_it6 ppo2_it7 ppo2_it7 ppo2_it6 ppo2_it2 teacher    total
ppo2_it020    -       4/8      4/8      2/8      1/8      2/8      2/8      1/8      6/8       22/64 (34%)
ppo2_it060   4/8       -       6/8      4/8      3/8      3/8      1/8      3/8      7/8       31/64 (48%)
w_dg2_64     4/8      2/8       -       2/8      1/8      0/8      4/8      0/8      5/8       18/64 (28%)
ppo2_it690   6/8      4/8      6/8       -       3/8      4/8      2/8      2/8      6/8       33/64 (52%)
ppo2_it700   7/8      5/8      7/8      3/8       -       1/8      0/8      5/8      7/8       35/64 (55%)
ppo2_it710   6/8      5/8      8/8      2/8      7/8       -       3/8      3/8      6/8       40/64 (62%)
ppo2_it610   6/8      7/8      4/8      4/8      8/8      5/8       -       4/8      8/8       46/64 (72%)
ppo2_it290   6/8      5/8      8/8      6/8      3/8      5/8      4/8       -       8/8       45/64 (70%)
teacher      2/8      1/8      3/8      2/8      1/8      2/8      0/8      0/8       -        11/64 (17%)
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

Gauntlets for models/ppo2_it690.py:
```
vs CPU Ryu      0/2   hp 0 -  77   17 - 131
vs CPU E.Honda  1/2   hp 141 -   2   0 -  65
vs CPU Blanka   1/2   hp 20 -   0   0 -   6
vs CPU Guile    0/2   hp 0 - 117   6 -  95
vs CPU Ken      0/2   hp 0 -  36   0 -  21
vs CPU Chun-Li  2/2   hp 94 -  57   94 -  57
vs CPU Zangief  0/2   hp 0 -  67   0 -  95
vs CPU Dhalsim  2/2   hp 127 -   0   88 -   5
vs CPU M.Bison  0/2   hp 0 - 160   0 - 176
vs CPU Sagat    2/2   hp 14 -   0   102 -  68
vs CPU Balrog   2/2   hp 125 -   0   125 -   0
vs CPU Vega     2/2   hp 125 -  29   167 -  60
total 12/24
---
vs CPU Ryu      2/2   hp 117 -   0   117 -   0
vs CPU E.Honda  2/2   hp 119 -   0   126 -   0
vs CPU Blanka   2/2   hp 51 -   0   97 -   0
vs CPU Guile    2/2   hp 131 -   1   6 -   0
vs CPU Ken      2/2   hp 136 -   0   80 -   0
vs CPU Chun-Li  1/2   hp 36 -  47   108 -  91
vs CPU Zangief  2/2   hp 148 -   0   176 -   0
vs CPU Dhalsim  2/2   hp 106 -   0   23 -   3
vs CPU M.Bison  1/2   hp 14 -   0   0 - 172
vs CPU Sagat    2/2   hp 82 -  49   128 -   0
vs CPU Balrog   2/2   hp 136 -   0   136 -   0
vs CPU Vega     2/2   hp 36 -   1   124 -   0
total 22/24
```

Gauntlets for models/ppo2_it700.py:
```
vs CPU Ryu      0/2   hp 0 - 123   0 - 158
vs CPU E.Honda  1/2   hp 0 -  22   95 -  10
vs CPU Blanka   1/2   hp 0 -   4   24 -  10
vs CPU Guile    2/2   hp 119 -  89   67 -  46
vs CPU Ken      1/2   hp 71 -   0   0 -   0
vs CPU Chun-Li  0/2   hp 0 - 132   0 - 132
vs CPU Zangief  0/2   hp 0 -  63   0 -  45
vs CPU Dhalsim  1/2   hp 74 -  27   0 -  48
vs CPU M.Bison  0/2   hp 0 -  26   0 - 130
vs CPU Sagat    1/2   hp 4 -  80   144 -  87
vs CPU Balrog   2/2   hp 128 -   0   128 -   0
vs CPU Vega     2/2   hp 98 -  58   15 -   0
total 11/24
---
vs CPU Ryu      2/2   hp 29 -   0   145 -   0
vs CPU E.Honda  2/2   hp 86 -   0   165 -   0
vs CPU Blanka   2/2   hp 137 -   0   59 -   0
vs CPU Guile    2/2   hp 160 -   0   114 -   0
vs CPU Ken      1/2   hp 52 -   0   0 -   1
vs CPU Chun-Li  1/2   hp 2 -   9   101 -   0
vs CPU Zangief  2/2   hp 162 -   0   111 -   0
vs CPU Dhalsim  1/2   hp 160 -   0   0 - 117
vs CPU M.Bison  0/2   hp 0 - 152   0 -  67
vs CPU Sagat    1/2   hp 0 -  60   30 -   0
vs CPU Balrog   2/2   hp 117 -   0   117 -   0
vs CPU Vega     2/2   hp 88 -   0   70 -   0
total 18/24
```

Gauntlets for models/ppo2_it710.py:
```
vs CPU Ryu      1/2   hp 0 - 135   95 -  70
vs CPU E.Honda  2/2   hp 126 -   0   133 -   7
vs CPU Blanka   2/2   hp 176 -   0   118 -   0
vs CPU Guile    2/2   hp 83 -  55   93 -  46
vs CPU Ken      1/2   hp 112 -   0   0 - 154
vs CPU Chun-Li  2/2   hp 108 -   1   108 -   1
vs CPU Zangief  0/2   hp 0 -  53   0 - 169
vs CPU Dhalsim  1/2   hp 0 -  93   39 -  18
vs CPU M.Bison  0/2   hp 0 - 168   0 - 125
vs CPU Sagat    1/2   hp 0 -  70   134 -  17
vs CPU Balrog   2/2   hp 108 -   0   108 -   0
vs CPU Vega     2/2   hp 114 -  52   42 -   0
total 16/24
---
vs CPU Ryu      2/2   hp 31 -   8   96 -   0
vs CPU E.Honda  2/2   hp 168 -   0   132 -   0
vs CPU Blanka   2/2   hp 38 -   0   122 -   0
vs CPU Guile    2/2   hp 83 -   1   72 -   0
vs CPU Ken      2/2   hp 57 -   0   161 -   0
vs CPU Chun-Li  2/2   hp 149 -   0   77 -  68
vs CPU Zangief  2/2   hp 176 -   0   148 -   0
vs CPU Dhalsim  2/2   hp 163 -   0   55 -   0
vs CPU M.Bison  0/2   hp 0 -  10   0 - 168
vs CPU Sagat    1/2   hp 122 -   0   0 -  62
vs CPU Balrog   2/2   hp 106 -   0   106 -   0
vs CPU Vega     2/2   hp 133 -   1   152 -   0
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
