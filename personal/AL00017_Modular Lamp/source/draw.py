import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from sec import *
OUT='/mnt/project-files/modular-lamp/drawings/'
import os; os.makedirs(OUT,exist_ok=True)
def fill(ax,geom,fc='#cfe3f5',ec='#1f4e79'):
    gs=[geom] if geom.geom_type=='Polygon' else list(geom.geoms)
    for g in gs:
        if g.geom_type!='Polygon': continue
        ax.add_patch(MP(np.array(g.exterior.coords),closed=True,fc=fc,ec=ec,lw=1.0,hatch='////'))
        for i in g.interiors:
            ax.add_patch(MP(np.array(i.coords),closed=True,fc='white',ec=ec,lw=1.0))
def hdim(ax,x0,x1,y,txt,above=True,col='#c00000'):
    ax.annotate('',(x0,y),(x1,y),arrowprops=dict(arrowstyle='<->',color=col,lw=0.9,shrinkA=0,shrinkB=0))
    ax.text((x0+x1)/2,y+(0.6 if above else -0.6),txt,ha='center',va='bottom' if above else 'top',color=col,fontsize=8.5,fontweight='bold',
            bbox=dict(fc='white',ec='none',pad=0.5,alpha=0.85))
def vdim(ax,y0,y1,x,txt,right=True,col='#c00000'):
    ax.annotate('',(x,y0),(x,y1),arrowprops=dict(arrowstyle='<->',color=col,lw=0.9,shrinkA=0,shrinkB=0))
    ax.text(x+(0.6 if right else -0.6),(y0+y1)/2,txt,ha='left' if right else 'right',va='center',color=col,fontsize=8.5,fontweight='bold',
            bbox=dict(fc='white',ec='none',pad=0.5,alpha=0.85))
def ext(ax,pts):
    for (a,b) in pts: ax.plot(*zip(a,b),color='#c00000',lw=0.4,ls=':')
def topview(ax,m,zs):
    zs=sorted(zs)
    for i,z in enumerate(zs):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        if s is None: continue
        for pl in s.discrete:
            ax.plot(pl[:,0],pl[:,1],color='#1f4e79' if i==len(zs)-1 else '#7f9fbf',lw=1.1 if i==len(zs)-1 else 0.6,ls='-' if i==len(zs)-1 else '--')
    ax.set_aspect('equal'); ax.axhline(0,color='0.6',lw=0.4,ls='-.'); ax.axvline(0,color='0.6',lw=0.4,ls='-.')
def secview(ax,poly):
    fill(ax,poly); ax.set_aspect('equal'); ax.axvline(0,color='0.6',lw=0.5,ls='-.')
def sheet(name,title,subtitle,m,topz,dims,notes,fname,lim):
    fig=plt.figure(figsize=(17,11),dpi=110)
    fig.suptitle(title,fontsize=17,fontweight='bold',x=0.03,ha='left',y=0.975)
    fig.text(0.03,0.935,subtitle,fontsize=10.5,color='0.25')
    axT=fig.add_axes([0.03,0.30,0.30,0.60]); axF=fig.add_axes([0.36,0.48,0.62,0.42]); axS=fig.add_axes([0.36,0.05,0.62,0.40])
    topview(axT,m,topz); axT.set_title('TOP VIEW (looking down, as installed)',fontsize=11,fontweight='bold')
    pf=section(m,'y'); ps=section(m,'x')
    secview(axF,pf); axF.set_title('FRONT VIEW, cut through the centre (A-A, left-right)',fontsize=11,fontweight='bold')
    secview(axS,ps); axS.set_title('SIDE VIEW, cut through the centre (B-B, front-back, turned 90°)',fontsize=11,fontweight='bold')
    for ax,(xl,yl) in zip((axT,axF,axS),lim):
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.tick_params(labelsize=7); ax.grid(alpha=0.15)
    dims(axT,axF,axS,pf,ps)
    fig.text(0.03,0.27,'\n'.join(notes),fontsize=9.5,va='top',family='DejaVu Sans',linespacing=1.45)
    fig.text(0.03,0.012,'All numbers are measured from the actual STL being printed (sliced by script), in mm. Ø = diameter. Grey dashed lines in top view = hidden/lower edges.',fontsize=8.5,color='0.35')
    fig.savefig(OUT+fname,dpi=110); plt.close(fig); print('saved',fname)
