"""Complete the author-facing structural outline set and title guide.

Existing custom chapter outlines are preserved. Missing outlines are synchronized
to the actual manuscript structure, explicitly labeled as review outlines.
"""
from pathlib import Path
import json
import re

root=Path(__file__).resolve().parents[1]
structure=json.loads((root/'Manuscript'/'structure.json').read_text(encoding='utf-8'))
directory=root/'Outlines'/'Chapter_Outlines'
directory.mkdir(exist_ok=True)
briefs=[
 'Value a change in consumption risk using expected utility, certainty equivalents and explicit preference assumptions.',
 'Show how statewise transfers create collective sharing and separate efficiency from voluntary participation.',
 'Identify common dependence, concentration and the difference between average stability and a finite guarantee.',
 'Separate transfers across dates from actions changing probability, severity and remaining exposure.',
 'Turn a sharing arrangement into a fixed funded promise and identify actual payment and investor participation.',
 'Choose coverage under specified marginal and fixed costs; identify which assumptions create a deductible.',
 'Restrict contracts to evidence and examine reporting, verification, basis risk, settlement and operational delivery.',
 'Require the recommended action to beat actual alternatives and price the risk it implements, including other coverage.',
 'Condition expected costs on the people who actually choose to buy and distinguish repricing from competitive entry.',
 'Compare self-selection constraints, competitive deviations and preference heterogeneity instead of equating a menu with equilibrium.',
 'Separate improved prediction and productive information from protection against future reclassification and chosen redistribution.',
 'Explain how trust, cash, complexity and inertia alter observed demand and the interpretation of contract choices.',
 'Separate reserves, current surplus, capital costs, tail standards and the legal-entity location of usable backing.',
 'Value claims and assets jointly, distinguishing physical means, state prices, duration matching and hedge objectives.',
 'Follow the shortfall behind a nominal guarantee and the additional resources needed to make it credible.',
 'Add cash deadlines, forced sales, surrender incentives and product-specific coordination risks.',
 'Transfer a specified layer to another funded bearer and consolidate the resources and costs of all participants.',
 'Learn from repeated observations while distinguishing prediction, parameter persistence, reporting and premium risk.',
 'Fund a renewal right that must survive voluntary exit and compare cohort-based and asset-based future promises.',
 'Allocate gains, residual risk and control through prices, ownership, governance and distribution.',
 'Use compulsory participation and public instruments while retaining incentives, fiscal resources and distinct protection objectives.',
 'Add treatment utility, provider choices, duration and the interaction of public floors with private care benefits.',
 'Specify who consumes after death or survival and trace mortality credits, selection and systematic longevity.',
 'Introduce third-party harm and show how timely cash can preserve a productive activity under financing constraints.',
 'Combine changing hazards, common losses, network transmission, prevention externalities and explicit funding layers.',
 'Connect zero-sum financial transfers to real choices, empirical identification, access, distribution and measured protection.'
]
existing_numbers={int(p.name[:2]) for p in directory.glob('*.md') if p.name[:2].isdigit()}
guide=['# The Theory of Insurance: Chapter Titles and Their Role','',
       'English textbook title guide, synchronized to the manuscript. Titles identify the economic question or added mechanism; no fictional story connection is imposed.','']
made=0
for part in structure['parts']:
    guide += ['## '+part['title'],'','| Chapter | Title | Meaning and place in the argument |','| --- | --- | --- |']
    for chapter in part['chapters']:
        number=chapter['number']
        source=(root/chapter['file']).read_text(encoding='utf-8')
        match=re.search(r'^\\chapter(?:\[[^\]]*\])?\{([^\n]*)\}',source,re.M)
        if not match:raise SystemExit(f'Cannot identify printed chapter title: {number}')
        title=match.group(1)
        brief=briefs[number-1]
        guide.append(f'| {number} | {title} | {brief} |')
        if number not in existing_numbers:
            sections=re.findall(r'^\\section\*?(?:\[[^\]]*\])?\{([^\n]*)\}',source,re.M)
            text=f'# Chapter {number}: {title}\n\nReview outline synchronized to the substantive manuscript, 7 December 2026.\n\n## Central mechanism\n\n{brief}\n\n## Development sequence\n\n'
            text+='\n'.join('- '+heading for heading in sections)+'\n\nThe full chapter supplies assumptions, original derivations and examples, limitations, literature attribution and exercises. The common-model atlas records which conclusions can be carried to other applications.\n'
            (directory/f'{number:02d}-review-outline.md').write_text(text,encoding='utf-8')
            made+=1
    guide.append('')
guide+=['## Title pattern','',
 'The first part names the value and limits of sharing. Contract and information titles then identify restrictions on feasible transfers. Financial and institutional titles focus on actual performance, time and control. The last part names applications whose extra primitives test the common framework, ending with economic consequences rather than a catalogue of products.','']
(root/'Outlines'/'chapter-titles-guide.md').write_text('\n'.join(guide),encoding='utf-8')
print(f'Created {made} missing review outlines; preserved custom outlines; synchronized the 26-chapter title guide.')
