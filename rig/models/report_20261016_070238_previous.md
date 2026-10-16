# Candidate report (2026-10-16 01:09, 112 min)

| rank | model | score | league | hardest CPU | default CPU |
|---|---|---|---|---|---|
| 1 | ppo2_it290 | 0.693 | 46/64 | 17/36 | 31/36 |
| 2 | ppo2_it390 | 0.662 | 43/64 | 14/36 | 33/36 |
| 3 | ppo2_it500 | 0.603 | 39/64 | 12/36 | 31/36 |
| 4 | ppo2_it490 | 0.601 | 36/64 | 16/36 | 30/36 |
| 5 | ppo2_it510 | 0.593 | 35/64 | 12/36 | 34/36 |
| 6 | ppo2_it060 | 0.593 | 35/64 | 16/36 | 30/36 |
| 7 | ppo2_it020 | 0.511 | 21/64 | 22/36 | 28/36 |
| 8 | w_dg2_64 | 0.430 | 15/64 | 14/36 | 31/36 |

League table (row beat column):

```
league after 2548s (row beat column / rounds played between them)
            ppo2_it0 ppo2_it0 w_dg2_64 ppo2_it4 ppo2_it5 ppo2_it5 ppo2_it2 ppo2_it3 teacher    total
ppo2_it020    -       4/8      4/8      3/8      0/8      3/8      0/8      1/8      6/8       21/64 (33%)
ppo2_it060   4/8       -       6/8      1/8      5/8      5/8      3/8      4/8      7/8       35/64 (55%)
w_dg2_64     4/8      2/8       -       2/8      0/8      2/8      0/8      0/8      5/8       15/64 (23%)
ppo2_it490   5/8      6/8      6/8       -       4/8      5/8      2/8      2/8      6/8       36/64 (56%)
ppo2_it500   8/8      3/8      8/8      4/8       -       2/8      3/8      4/8      7/8       39/64 (61%)
ppo2_it510   5/8      3/8      6/8      3/8      6/8       -       3/8      3/8      6/8       35/64 (55%)
ppo2_it290   6/8      5/8      8/8      6/8      5/8      5/8       -       5/8      6/8       46/64 (72%)
ppo2_it390   7/8      4/8      8/8      6/8      4/8      5/8      3/8       -       6/8       43/64 (67%)
teacher      2/8      1/8      3/8      2/8      1/8      2/8      2/8      2/8       -        15/64 (23%)
```

Gauntlets for models/ppo2_it020.py:
```
vs CPU Ryu      0/3   hp 0 -  91   0 - 112   0 -  91
vs CPU E.Honda  2/3   hp 60 -   3   69 -   8   0 -  83
vs CPU Blanka   3/3   hp 101 -   0   36 -  25   101 -   0
vs CPU Guile    1/3   hp 83 - 110   114 -  56   83 - 110
vs CPU Ken      3/3   hp 97 -   0   10 -   0   108 -   0
vs CPU Chun-Li  3/3   hp 42 -   5   42 -   5   42 -   5
vs CPU Zangief  0/3   hp 0 -  87   0 -  48   0 - 169
vs CPU Dhalsim  2/3   hp 117 -  41   48 -  16   3 -  51
vs CPU M.Bison  1/3   hp 20 -   0   0 - 159   0 - 138
vs CPU Sagat    1/3   hp 0 - 102   69 -  21   0 - 102
vs CPU Balrog   3/3   hp 114 -   0   114 -   0   114 -   0
vs CPU Vega     3/3   hp 115 -   0   25 -  17   115 -   0
total 22/36
---
vs CPU Ryu      3/3   hp 92 -   0   138 -   0   92 -   0
vs CPU E.Honda  3/3   hp 121 -   0   144 -   0   145 -   0
vs CPU Blanka   3/3   hp 100 -   0   104 -   0   100 -   0
vs CPU Guile    3/3   hp 96 -   0   161 -   0   96 -   0
vs CPU Ken      2/3   hp 0 -  17   33 -   9   108 -   0
vs CPU Chun-Li  3/3   hp 127 -   0   28 -  20   28 -  20
vs CPU Zangief  3/3   hp 131 -   0   111 -   0   21 -   0
vs CPU Dhalsim  2/3   hp 126 -   0   12 -  12   126 -   0
vs CPU M.Bison  0/3   hp 0 -   0   0 -  37   0 -   0
vs CPU Sagat    3/3   hp 72 -  24   52 -   1   72 -  24
vs CPU Balrog   0/3   hp 0 -   8   0 -   8   0 -   8
vs CPU Vega     3/3   hp 112 -   0   146 -   0   112 -   0
total 28/36
```

Gauntlets for models/ppo2_it060.py:
```
vs CPU Ryu      0/3   hp 55 - 101   10 - 125   55 - 101
vs CPU E.Honda  1/3   hp 0 - 117   32 -  27   0 - 134
vs CPU Blanka   2/3   hp 118 -  14   0 - 104   118 -  14
vs CPU Guile    2/3   hp 121 -  93   11 - 116   121 -  93
vs CPU Ken      2/3   hp 0 - 108   140 -   0   48 -  11
vs CPU Chun-Li  0/3   hp 0 -  21   0 -  21   0 -  21
vs CPU Zangief  0/3   hp 0 -  98   0 -  59   0 -  62
vs CPU Dhalsim  3/3   hp 115 -  53   71 -  14   74 -   0
vs CPU M.Bison  0/3   hp 0 -  74   0 - 144   0 - 109
vs CPU Sagat    0/3   hp 28 -  43   0 -  80   28 -  43
vs CPU Balrog   3/3   hp 83 -   0   83 -   0   83 -   0
vs CPU Vega     3/3   hp 109 -  21   25 -   2   109 -  21
total 16/36
---
vs CPU Ryu      3/3   hp 161 -   0   166 -   0   161 -   0
vs CPU E.Honda  3/3   hp 153 -   0   176 -   0   165 -   0
vs CPU Blanka   3/3   hp 83 -   0   134 -   0   83 -   0
vs CPU Guile    3/3   hp 156 -   0   43 -  26   156 -   0
vs CPU Ken      3/3   hp 5 -   0   146 -   2   23 -   0
vs CPU Chun-Li  3/3   hp 51 -   0   93 -  45   93 -  45
vs CPU Zangief  2/3   hp 176 -   0   131 -   0   0 -   2
vs CPU Dhalsim  3/3   hp 97 -   0   26 -   0   176 -   0
vs CPU M.Bison  0/3   hp 0 -   4   0 - 114   0 - 121
vs CPU Sagat    1/3   hp 14 -  24   104 -   0   14 -  24
vs CPU Balrog   3/3   hp 128 -   0   128 -   0   128 -   0
vs CPU Vega     3/3   hp 48 -  39   102 -   1   48 -  39
total 30/36
```

Gauntlets for models/w_dg2_64.py:
```
vs CPU Ryu      0/3   hp 0 - 172   0 - 176   0 - 172
vs CPU E.Honda  2/3   hp 20 -   0   4 -   0   0 - 139
vs CPU Blanka   2/3   hp 50 -   0   0 -  36   50 -   0
vs CPU Guile    3/3   hp 78 -  37   121 - 120   78 -  37
vs CPU Ken      1/3   hp 9 -   0   0 -  26   0 -  49
vs CPU Chun-Li  0/3   hp 0 - 116   0 - 116   0 - 116
vs CPU Zangief  0/3   hp 0 - 111   0 - 125   0 -  94
vs CPU Dhalsim  1/3   hp 113 -   0   0 -  12   0 -  60
vs CPU M.Bison  0/3   hp 0 - 166   0 -  65   0 -  28
vs CPU Sagat    0/3   hp 0 -  85   29 -  55   0 -  85
vs CPU Balrog   3/3   hp 89 -   0   89 -   0   89 -   0
vs CPU Vega     2/3   hp 98 -  57   0 -  85   98 -  57
total 14/36
---
vs CPU Ryu      1/3   hp 0 - 107   144 -   0   0 - 107
vs CPU E.Honda  3/3   hp 148 -   0   67 -   0   71 -   0
vs CPU Blanka   3/3   hp 98 -   0   176 -   0   98 -   0
vs CPU Guile    3/3   hp 93 -   5   145 -   0   93 -   5
vs CPU Ken      2/3   hp 0 -  42   154 -   0   46 -   0
vs CPU Chun-Li  3/3   hp 66 -   5   42 -  17   42 -  17
vs CPU Zangief  3/3   hp 176 -   0   148 -   0   122 -   0
vs CPU Dhalsim  3/3   hp 124 -   0   23 -   0   111 -   0
vs CPU M.Bison  1/3   hp 74 -   0   0 -  15   0 -   9
vs CPU Sagat    3/3   hp 133 -   0   103 -   2   133 -   0
vs CPU Balrog   3/3   hp 136 -   0   136 -   0   136 -   0
vs CPU Vega     3/3   hp 45 -   3   138 -   0   45 -   3
total 31/36
```

Gauntlets for models/ppo2_it490.py:
```
vs CPU Ryu      1/3   hp 10 -  90   81 -  71   10 -  90
vs CPU E.Honda  3/3   hp 113 -   0   60 -  30   22 -   6
vs CPU Blanka   3/3   hp 91 -  63   125 -   0   91 -  63
vs CPU Guile    2/3   hp 119 -  62   0 -  61   119 -  62
vs CPU Ken      0/3   hp 0 -  24   24 -  83   0 -   9
vs CPU Chun-Li  0/3   hp 29 -  50   29 -  50   29 -  50
vs CPU Zangief  0/3   hp 0 -  69   0 -  49   0 - 106
vs CPU Dhalsim  3/3   hp 166 -   6   105 -  19   49 -  40
vs CPU M.Bison  0/3   hp 0 - 160   0 -  81   0 - 119
vs CPU Sagat    1/3   hp 35 -  51   120 -  26   35 -  51
vs CPU Balrog   3/3   hp 38 -   0   38 -   0   38 -   0
vs CPU Vega     0/3   hp 18 -  42   0 - 126   18 -  42
total 16/36
---
vs CPU Ryu      3/3   hp 156 -   0   141 -   0   156 -   0
vs CPU E.Honda  3/3   hp 141 -   0   122 -   0   164 -   0
vs CPU Blanka   3/3   hp 169 -   0   123 -   0   169 -   0
vs CPU Guile    3/3   hp 110 -   0   98 -  11   110 -   0
vs CPU Ken      2/3   hp 99 -   0   6 -  15   101 -   0
vs CPU Chun-Li  1/3   hp 61 -  16   0 -  75   0 -  75
vs CPU Zangief  3/3   hp 131 -   0   176 -   0   139 -   0
vs CPU Dhalsim  3/3   hp 77 -   0   43 -  21   68 -   0
vs CPU M.Bison  0/3   hp 0 -  90   0 - 117   0 -  16
vs CPU Sagat    3/3   hp 111 -   0   40 -  20   111 -   0
vs CPU Balrog   3/3   hp 1 -   0   1 -   0   1 -   0
vs CPU Vega     3/3   hp 131 -   0   95 -   0   131 -   0
total 30/36
```

Gauntlets for models/ppo2_it500.py:
```
vs CPU Ryu      0/3   hp 3 -  70   0 - 102   3 -  70
vs CPU E.Honda  1/3   hp 58 -   0   0 -  75   22 -  35
vs CPU Blanka   3/3   hp 156 -   0   31 -  15   156 -   0
vs CPU Guile    2/3   hp 126 -  87   0 -  93   126 -  87
vs CPU Ken      1/3   hp 0 -  84   17 -   0   0 -  22
vs CPU Chun-Li  0/3   hp 29 -  45   29 -  45   29 -  45
vs CPU Zangief  0/3   hp 0 -  44   0 -  41   0 - 102
vs CPU Dhalsim  1/3   hp 171 -   0   0 -  61   0 -  96
vs CPU M.Bison  0/3   hp 0 - 103   0 - 147   0 - 104
vs CPU Sagat    0/3   hp 6 -  66   44 -  76   6 -  66
vs CPU Balrog   3/3   hp 55 -   0   55 -   0   55 -   0
vs CPU Vega     1/3   hp 33 -  54   3 -   0   33 -  54
total 12/36
---
vs CPU Ryu      3/3   hp 75 -   0   156 -   0   75 -   0
vs CPU E.Honda  3/3   hp 102 -   0   116 -   0   56 -   0
vs CPU Blanka   3/3   hp 153 -   0   176 -   0   153 -   0
vs CPU Guile    3/3   hp 80 -   0   133 -   0   80 -   0
vs CPU Ken      2/3   hp 0 -  76   117 -   0   126 -   0
vs CPU Chun-Li  3/3   hp 55 -  43   47 -   0   47 -   0
vs CPU Zangief  3/3   hp 131 -   0   131 -   0   104 -   0
vs CPU Dhalsim  3/3   hp 176 -   0   51 -   5   106 -   0
vs CPU M.Bison  0/3   hp 0 -   4   0 -  96   0 -  72
vs CPU Sagat    2/3   hp 99 -   0   0 - 131   99 -   0
vs CPU Balrog   3/3   hp 128 -   0   128 -   0   128 -   0
vs CPU Vega     3/3   hp 8 -   3   151 -   0   8 -   3
total 31/36
```

Gauntlets for models/ppo2_it510.py:
```
vs CPU Ryu      0/3   hp 0 - 107   0 - 125   0 - 107
vs CPU E.Honda  2/3   hp 2 -  23   30 -   1   89 -   0
vs CPU Blanka   1/3   hp 0 - 104   59 -  21   0 - 104
vs CPU Guile    2/3   hp 82 -  48   30 -  39   82 -  48
vs CPU Ken      3/3   hp 50 -  26   95 -   0   26 -   0
vs CPU Chun-Li  0/3   hp 52 -  67   52 -  67   52 -  67
vs CPU Zangief  0/3   hp 0 - 126   0 - 135   0 -  42
vs CPU Dhalsim  0/3   hp 0 -  54   0 - 138   41 -  78
vs CPU M.Bison  0/3   hp 0 - 136   0 - 127   0 -  72
vs CPU Sagat    1/3   hp 33 -  35   84 -  67   33 -  35
vs CPU Balrog   3/3   hp 73 -   0   73 -   0   73 -   0
vs CPU Vega     0/3   hp 0 -  53   0 -   4   0 -  53
total 12/36
---
vs CPU Ryu      3/3   hp 89 -   0   73 -   0   89 -   0
vs CPU E.Honda  2/3   hp 119 -   0   0 -  12   168 -   0
vs CPU Blanka   3/3   hp 169 -   0   123 -   0   169 -   0
vs CPU Guile    3/3   hp 155 -   0   131 -   0   155 -   0
vs CPU Ken      3/3   hp 30 -   0   88 -   0   39 -   0
vs CPU Chun-Li  3/3   hp 171 -   0   136 -   2   136 -   2
vs CPU Zangief  3/3   hp 120 -   0   132 -   0   149 -   0
vs CPU Dhalsim  3/3   hp 176 -   0   44 -  15   166 -   0
vs CPU M.Bison  2/3   hp 29 -   0   0 - 158   44 -  18
vs CPU Sagat    3/3   hp 111 -   0   89 -   0   111 -   0
vs CPU Balrog   3/3   hp 15 -   0   15 -   0   15 -   0
vs CPU Vega     3/3   hp 66 -   3   100 -  42   66 -   3
total 34/36
```

Gauntlets for models/ppo2_it290.py:
```
vs CPU Ryu      0/3   hp 0 - 135   0 - 158   0 - 135
vs CPU E.Honda  3/3   hp 76 -   5   113 -   0   55 -   7
vs CPU Blanka   0/3   hp 0 -  69   0 -  75   0 -  69
vs CPU Guile    2/3   hp 79 -  59   58 -  87   79 -  59
vs CPU Ken      2/3   hp 86 -   0   2 -   0   0 -  28
vs CPU Chun-Li  0/3   hp 17 -  50   17 -  50   17 -  50
vs CPU Zangief  0/3   hp 0 -  68   0 -  89   0 - 138
vs CPU Dhalsim  2/3   hp 72 -   2   11 -  23   113 -   0
vs CPU M.Bison  0/3   hp 0 - 103   0 -  66   0 -  54
vs CPU Sagat    2/3   hp 101 -  54   0 -  74   101 -  54
vs CPU Balrog   3/3   hp 144 -   0   144 -   0   144 -   0
vs CPU Vega     3/3   hp 131 -   0   100 -  24   131 -   0
total 17/36
---
vs CPU Ryu      3/3   hp 82 -   0   109 -  11   82 -   0
vs CPU E.Honda  3/3   hp 61 -   0   110 -   0   95 -   5
vs CPU Blanka   3/3   hp 86 -   0   124 -   0   86 -   0
vs CPU Guile    3/3   hp 156 -  53   91 -   0   156 -  53
vs CPU Ken      3/3   hp 70 -   0   113 -   0   113 -   0
vs CPU Chun-Li  3/3   hp 31 -  23   156 -   0   156 -   0
vs CPU Zangief  3/3   hp 87 -   0   132 -   0   63 -   0
vs CPU Dhalsim  3/3   hp 64 -   5   176 -   0   151 -   0
vs CPU M.Bison  0/3   hp 0 -  75   0 - 126   0 -  52
vs CPU Sagat    1/3   hp 0 -   4   107 -  23   0 -   4
vs CPU Balrog   3/3   hp 105 -   0   105 -   0   105 -   0
vs CPU Vega     3/3   hp 105 -   7   109 -   0   105 -   7
total 31/36
```

Gauntlets for models/ppo2_it390.py:
```
vs CPU Ryu      0/3   hp 47 -  49   0 -  89   47 -  49
vs CPU E.Honda  2/3   hp 0 -  35   39 -   0   69 -  18
vs CPU Blanka   2/3   hp 113 -  35   0 -  29   113 -  35
vs CPU Guile    1/3   hp 0 -  57   83 -  58   0 -  57
vs CPU Ken      1/3   hp 0 -  50   48 -   0   0 -  73
vs CPU Chun-Li  0/3   hp 42 -  83   42 -  83   42 -  83
vs CPU Zangief  0/3   hp 0 -  97   0 -  85   0 - 102
vs CPU Dhalsim  1/3   hp 13 -  36   3 -   3   51 -  18
vs CPU M.Bison  0/3   hp 0 - 108   0 - 129   0 -  40
vs CPU Sagat    3/3   hp 150 -  21   5 -   4   150 -  21
vs CPU Balrog   3/3   hp 73 -   0   73 -   0   73 -   0
vs CPU Vega     1/3   hp 84 -  99   71 -   3   84 -  99
total 14/36
---
vs CPU Ryu      3/3   hp 101 -   0   11 -   8   101 -   0
vs CPU E.Honda  3/3   hp 92 -   0   105 -   0   151 -   0
vs CPU Blanka   3/3   hp 171 -   0   168 -   0   171 -   0
vs CPU Guile    3/3   hp 147 -   0   151 -   3   147 -   0
vs CPU Ken      2/3   hp 119 -   0   171 -   0   0 -  42
vs CPU Chun-Li  3/3   hp 96 -   2   136 -   0   136 -   0
vs CPU Zangief  3/3   hp 93 -   0   176 -   0   149 -   0
vs CPU Dhalsim  3/3   hp 99 -   0   176 -   0   166 -   0
vs CPU M.Bison  1/3   hp 0 - 115   0 - 143   31 -   0
vs CPU Sagat    3/3   hp 122 -   0   37 -   2   122 -   0
vs CPU Balrog   3/3   hp 79 -   0   79 -   0   79 -   0
vs CPU Vega     3/3   hp 77 -   0   58 -  25   77 -   0
total 33/36
```
