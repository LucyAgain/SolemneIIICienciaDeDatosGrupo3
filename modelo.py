"""Transformaciones compartidas por cuaderno y aplicación."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

BASE = ['age','job','marital','education','default','balance','housing','loan','pdays','previous','poutcome']
NUM = ['age','balance','pdays','previous']
CAT = [c for c in BASE if c not in NUM]
NEW = ['contacto_previo','saldo_log','numero_prestamos']

class Atributos(BaseEstimator, TransformerMixin):
    def __init__(self, nuevos=True):
        self.nuevos = nuevos
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        z = X[BASE].copy()
        if self.nuevos:
            z['contacto_previo'] = (z.pdays >= 0).astype(int)
            z['saldo_log'] = np.sign(z.balance) * np.log1p(np.abs(z.balance))
            z['numero_prestamos'] = (z.housing == 'yes').astype(int) + (z.loan == 'yes').astype(int)
        # -1 es ausencia estructural de contacto, no un número de días.
        z['pdays'] = z.pdays.replace(-1, np.nan)
        return z

def pipeline(nuevos=True):
    num = NUM + (NEW if nuevos else [])
    prep = ColumnTransformer([
        ('num', Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('scale',StandardScaler())]),num),
        ('cat',Pipeline([('impute',SimpleImputer(strategy='constant',fill_value='unknown')),('onehot',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),CAT)
    ])
    return Pipeline([('atributos',Atributos(nuevos)),('prep',prep),('clf',LogisticRegression(class_weight='balanced',max_iter=2000,solver='lbfgs'))])

def validar(df, categorias):
    faltan = sorted(set(BASE)-set(df.columns))
    if faltan: raise ValueError('Faltan columnas: '+', '.join(faltan))
    if len(df)==0: raise ValueError('El archivo no contiene registros.')
    if len(df)>5000: raise ValueError('Máximo 5000 registros por carga.')
    z=df[BASE].copy()
    if z.isna().any().any() or (z=='').any().any(): raise ValueError('Hay celdas vacías. Complete los números y use unknown para categorías desconocidas permitidas.')
    for c in NUM:
        z[c]=pd.to_numeric(z[c],errors='coerce')
        if not np.isfinite(z[c]).all(): raise ValueError(f'{c}: ingrese números finitos.')
    for c in ['age','pdays','previous']:
        if (z[c]%1 != 0).any(): raise ValueError(f'{c}: debe ser un entero.')
    if not z.age.between(18,100).all(): raise ValueError('age debe estar entre 18 y 100 años (alcance del prototipo).')
    if (z.previous<0).any() or (z.pdays < -1).any(): raise ValueError('previous debe ser ≥0 y pdays ≥-1.')
    for c in CAT:
        if not z[c].isin(categorias[c]).all(): raise ValueError(f'{c}: categorías válidas: '+', '.join(categorias[c]))
    return z
