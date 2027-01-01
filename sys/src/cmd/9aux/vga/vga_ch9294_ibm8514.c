/*
 * Chrontel
 * CH9294 Dual Enhanced Graphics Clock Generator.
 */

#include <u.h>
#include <libc.h>
#include <bio.h>
#include "pci.h"
#include "vga.h"

/* ---- ch9294.c ---- */
typedef struct {
	char*	name[2];
	ulong	frequency[16];
} Pattern;

static Pattern patterns[] = {
	{ "e", "E",		/* Tseng */
	 50350000,  56644000,  65000000,  72000000,  80000000,  89800000,  63000000,  75000000,
	 VgaFreq0,  VgaFreq1,  31500000,  36000000,  40000000,  44900000,  50000000,  65000000,
	},
	{ "g", "G",		/* S3, IIT */
	 VgaFreq0,  VgaFreq1,  40000000,  72000000,  50000000,  77000000,  36000000,  44900000,
	130000000, 120000000,  80000000,  31500000, 110000000,  65000000,  75000000,  94500000,
	},
	{ "k", "K",		/* Avance Logic */
	 50350000,  56644000,  89800000,  72000000,  75000000,  65000000,  63000000,  80000000,
	 57272000,  85000000,  94000000,  96000000, 100000000, 108000000, 110000000,  77000000,
	},

	{ 0,
	},
};

static void
init(Vga* vga, Ctlr* ctlr)
{
	Pattern *pattern;
	char *p;
	int f, fmin, index, divisor, maxdivisor;

	if(ctlr->flag & Finit)
		return;

	if(vga->f[0] == 0)
		vga->f[0] = vga->mode->frequency;

	if((p = strchr(ctlr->name, '-')) == 0)
		error("%s: unknown pattern\n", ctlr->name);
	p++;

	for(pattern = patterns; pattern->name[0]; pattern++){
		if(strcmp(pattern->name[0], p) == 0)
			break;
		if(pattern->name[1] && strcmp(pattern->name[1], p) == 0)
			break;
	}
	if(pattern->name[0] == 0)
		error("%s: unknown pattern\n", ctlr->name);

	maxdivisor = 1;
	if(vga->ctlr && (vga->ctlr->flag & Hclkdiv))
		maxdivisor = 8;
	fmin = vga->f[0];
	for(index = 0; index < 16; index++){
		for(divisor = 1; divisor <= maxdivisor; divisor <<= 1){
			f = vga->f[0] - pattern->frequency[index]/divisor;
			if(f < 0)
				f = -f;
			if(f < fmin){
				/*vga->f = pattern->frequency[index];*/
				fmin = f;
				vga->d[0] = divisor;
				vga->i[0] = index;
			}
		}
	}

	if(fmin > (vga->f[0]*5)/100)
		error("%s: can't find frequency %ld\n", ctlr->name, vga->f[0]);
	ctlr->flag |= Finit;
}

Ctlr ch9294 = {
	"ch9294",			/* name */
	0,				/* snarf */
	0,				/* options */
	init,				/* init */
	0,				/* load */
	0,				/* dump */
};

/* ---- ibm8514.c ---- */
/*
 * IBM 8514/A Graphics Coprocessor.
 */
enum {
	Subsys		= 0x42E8,	/* Subsystem Status (R), Control (W) */
	Advfunc		= 0x4AE8,	/* Advanced Function Control */
	CurY		= 0x82E8,	/* Current Y Position */
	CurX		= 0x86E8,	/* Current X Position */
	DestyAxstp	= 0x8AE8,	/* Destination Y Position/Axial Step Constant */
	DestxDiastp	= 0x8EE8,	/* Destination X Position/Diagonal Step Constant */
	ErrTerm		= 0x92E8,	/* Error Term */
	MajAxisPcnt	= 0x96E8,	/* Major Axis Pixel Count */
	GPstat		= 0x9AE8,	/* Graphics Processor Status (R) */
	Cmd		= 0x9AE8,	/* Drawing Command (W) */
	ShortStroke	= 0x9EE8,	/* Short Stroke Vector (W) */
	BkgdColor	= 0xA2E8,	/* Background Colour */
	FrgdColor	= 0xA6E8,	/* Foreground Colour */
	WrtMask		= 0xAAE8,	/* Bitplane Write Mask */
	RdMask		= 0xAEE8,	/* Bitplane Read Mask */
	ColorCmp	= 0xB2E8,	/* Colour Compare */
	BkgdMix		= 0xB6E8,	/* Background Mix */
	FrgdMix		= 0xBAE8,	/* Foreground Mix */
	Multifunc	= 0xBEE8,	/* Multifunction Control */
	PixTrans	= 0xE2E8,	/* Pixel Data Transfer */
};

enum {					/* Multifunc Index */
	MinAxisPcnt	= 0x0000,	/* Minor Axis Pixel Count */
	ScissorsT	= 0x1000,	/* Top Scissors */
	ScissorsL	= 0x2000,	/* Left Scissors */
	ScissorsB	= 0x3000,	/* Bottom Scissors */
	ScissorsR	= 0x4000,	/* Right Scissors */
	MemCntl		= 0x5000,	/* Memory Control */
	PixCntl		= 0xA000,	/* Pixel Control */
	MultMisc	= 0xE000,	/* Miscellaneous Multifunction Control (S3) */
	ReadSel		= 0xF000,	/* Read Register Select (S3) */
};

static void
load(Vga* vga, Ctlr*)
{
	outportw(Pixmask, 0x00);
	outportw(Subsys, 0x8000|0x1000);
	outportw(Subsys, 0x4000|0x1000);
	outportw(Pixmask, 0xFF);

	outportw(FrgdMix, 0x47);
	outportw(BkgdMix, 0x07);

	outportw(Multifunc, ScissorsT|0x000);
	outportw(Multifunc, ScissorsL|0x000);
	outportw(Multifunc, ScissorsB|(vga->vmz/vga->mode->x-1));
	outportw(Multifunc, ScissorsR|(vga->mode->x-1));

	outportw(WrtMask, 0xFFFF);
	outportw(Multifunc, PixCntl|0x0000);
}

static void
dump(Vga*, Ctlr* ctlr)
{
	printitem(ctlr->name, "Advfunc");
	Bprint(&stdout, "%9.4uX\n", inportw(Advfunc));
	printitem(ctlr->name, "Subsys");
	Bprint(&stdout, "%9.4uX\n", inportw(Subsys));
}

Ctlr ibm8514 = {
	"ibm8514",			/* name */
	0,				/* snarf */
	0,				/* options */
	0,				/* init */
	load,				/* load */
	dump,				/* dump */
};
