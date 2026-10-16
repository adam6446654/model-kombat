# Candidate report (2026-10-16 08:21, 93 min)

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it800 | 0.708 | 44/64 | 13/24 | 22/24 |
| 2 | ppo2_it610 | 0.708 | 44/64 | 11/24 | 24/24 |
| 3 | ppo2_it710 | 0.698 | 40/64 | 16/24 | 21/24 |
| 4 | ppo2_it790 | 0.630 | 42/64 | 9/24 | 20/24 |
| 5 | ppo2_it060 | 0.589 | 34/64 | 10/24 | 21/24 |
| 6 | ppo2_it810 | 0.544 | 31/64 | 7/24 | 22/24 |
| 7 | ppo2_it020 | 0.521 | 20/64 | 17/24 | 18/24 |
| 8 | w_dg2_64 | 0.479 | 20/64 | 10/24 | 21/24 |

League table (row beat column):

```
league after 2638s (row beat column / rounds played between them)
            ppo2_it0 ppo2_it0 w_dg2_64 ppo2_it7 ppo2_it8 ppo2_it8 ppo2_it6 ppo2_it7 teacher    total
ppo2_it020    -       4/8      4/8      3/8      0/8      0/8      2/8      1/8      6/8       20/64 (31%)
ppo2_it060   4/8       -       6/8      6/8      0/8      7/8      1/8      3/8      7/8       34/64 (53%)
w_dg2_64     4/8      2/8       -       0/8      4/8      1/8      4/8      0/8      5/8       20/64 (31%)
ppo2_it790   5/8      2/8      8/8       -       5/8      6/8      6/8      2/8      8/8       42/64 (66%)
ppo2_it800   6/8      8/8      4/8      3/8       -       6/8      3/8      8/8      6/8       44/64 (69%)
ppo2_it810   8/8      1/8      7/8      2/8      2/8       -       2/8      4/8      5/8       31/64 (48%)
ppo2_it610   6/8      7/8      4/8      2/8      5/8      6/8       -       6/8      8/8       44/64 (69%)
ppo2_it710   7/8      5/8      8/8      6/8      0/8      4/8      2/8       -       8/8       40/64 (62%)
teacher      2/8      1/8      3/8      0/8      2/8      3/8      0/8      0/8       -        11/64 (17%)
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

Gauntlets for models/ppo2_it790.py:
```
vs CPU Ryu      0/2   hp 24 - 125   13 -  36
vs CPU E.Honda  0/2   hp 0 -  26   0 -  82
vs CPU Blanka   2/2   hp 107 -   0   121 -   0
vs CPU Guile    0/2   hp 22 -  55   23 -  67
vs CPU Ken      1/2   hp 0 -  85   92 -  11
vs CPU Chun-Li  2/2   hp 90 -  25   90 -  25
vs CPU Zangief  1/2   hp 36 -  23   0 -  58
vs CPU Dhalsim  2/2   hp 132 -  24   3 -   0
vs CPU M.Bison  0/2   hp 0 -  82   0 - 136
vs CPU Sagat    1/2   hp 72 -  74   132 -  86
vs CPU Balrog   0/2   hp 0 - 176   0 - 176
vs CPU Vega     0/2   hp 0 -  29   0 -  83
total 9/24
---
vs CPU Ryu      1/2   hp 0 -  99   88 -   0
vs CPU E.Honda  2/2   hp 109 -   0   144 -   0
vs CPU Blanka   2/2   hp 138 -   0   137 -   0
vs CPU Guile    2/2   hp 92 -   0   130 -   0
vs CPU Ken      2/2   hp 140 -   0   4 -   0
vs CPU Chun-Li  2/2   hp 151 -   0   107 -   0
vs CPU Zangief  2/2   hp 176 -   0   100 -   0
vs CPU Dhalsim  2/2   hp 176 -   0   92 -   0
vs CPU M.Bison  0/2   hp 0 -  41   0 -  62
vs CPU Sagat    1/2   hp 89 -  36   0 -  42
vs CPU Balrog   2/2   hp 97 -   0   97 -   0
vs CPU Vega     2/2   hp 14 -   9   44 -   3
total 20/24
```

Gauntlets for models/ppo2_it800.py:
```
vs CPU Ryu      0/2   hp 0 - 103   0 - 111
vs CPU E.Honda  2/2   hp 82 -   3   129 -   9
vs CPU Blanka   2/2   hp 47 -  43   121 -   4
vs CPU Guile    1/2   hp 114 -  94   0 - 150
vs CPU Ken      2/2   hp 57 -   0   164 -   0
vs CPU Chun-Li  0/2   hp 19 -  63   19 -  63
vs CPU Zangief  0/2   hp 0 -  77   0 -  34
vs CPU Dhalsim  2/2   hp 48 -  46   161 -   0
vs CPU M.Bison  0/2   hp 0 -  46   0 - 102
vs CPU Sagat    1/2   hp 0 - 103   135 -  50
vs CPU Balrog   2/2   hp 126 -   0   126 -   0
vs CPU Vega     1/2   hp 0 -  86   33 -   0
total 13/24
---
vs CPU Ryu      2/2   hp 154 -   0   79 -   0
vs CPU E.Honda  2/2   hp 126 -   0   176 -   0
vs CPU Blanka   2/2   hp 90 -   0   106 -   0
vs CPU Guile    2/2   hp 82 -  32   116 -   0
vs CPU Ken      2/2   hp 118 -   0   171 -   0
vs CPU Chun-Li  2/2   hp 113 -  58   95 -   9
vs CPU Zangief  2/2   hp 104 -   0   131 -   0
vs CPU Dhalsim  2/2   hp 176 -   0   93 -   0
vs CPU M.Bison  0/2   hp 0 -  64   0 -  62
vs CPU Sagat    2/2   hp 66 -   6   70 -   0
vs CPU Balrog   2/2   hp 168 -   0   168 -   0
vs CPU Vega     2/2   hp 158 -   0   3 -   2
total 22/24
```

Gauntlets for models/ppo2_it810.py:
```
vs CPU Ryu      0/2   hp 7 - 100   0 - 113
vs CPU E.Honda  2/2   hp 16 -   0   141 -   0
vs CPU Blanka   1/2   hp 87 -   0   0 -   0
vs CPU Guile    0/2   hp 32 -  53   36 -  57
vs CPU Ken      0/2   hp 0 -   0   0 -  84
vs CPU Chun-Li  0/2   hp 37 -  85   37 -  85
vs CPU Zangief  0/2   hp 0 -  73   0 -  44
vs CPU Dhalsim  1/2   hp 0 -  74   106 -   7
vs CPU M.Bison  0/2   hp 0 -  80   0 -  27
vs CPU Sagat    0/2   hp 22 -  72   32 -  68
vs CPU Balrog   2/2   hp 144 -   0   144 -   0
vs CPU Vega     1/2   hp 30 -   6   0 -  47
total 7/24
---
vs CPU Ryu      2/2   hp 88 -   0   92 -   0
vs CPU E.Honda  2/2   hp 112 -   0   120 -   0
vs CPU Blanka   2/2   hp 148 -   0   120 -   0
vs CPU Guile    2/2   hp 105 -   4   166 -   0
vs CPU Ken      2/2   hp 91 -   0   11 -   0
vs CPU Chun-Li  2/2   hp 58 -   3   126 -   7
vs CPU Zangief  2/2   hp 131 -   0   149 -   0
vs CPU Dhalsim  2/2   hp 144 -   0   41 -  22
vs CPU M.Bison  1/2   hp 21 -   0   0 -  68
vs CPU Sagat    1/2   hp 47 -   2   0 -  77
vs CPU Balrog   2/2   hp 116 -   0   116 -   0
vs CPU Vega     2/2   hp 140 -   0   119 -   0
total 22/24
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
