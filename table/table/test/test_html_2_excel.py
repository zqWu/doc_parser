import os

from html2excel import ExcelParser


# https://github.com/Annmayn/html2excel/blob/master/README.md
# input_file = '/tmp/text_file.html'
# output_file = '/tmp/converted_file.xlsx'
#
# parser = ExcelParser(input_file)
# parser.to_excel(output_file)


def test_html_to_excel_all():
    folder = 'html'
    all_files = os.listdir(folder)
    for a_file in all_files:
        if a_file.endswith('.html'):
            html_to_excel(file_name=a_file, folder=folder)


def html_to_excel(file_name, folder):
    input_file = f'{folder}/{file_name}'
    output_file = f'excel/{file_name}.xlsx'

    parser = ExcelParser(input_file)
    parser.to_excel(output_file)


if __name__ == '__main__':
    # html_to_excel('01.png.html', 'html')
    test_html_to_excel_all()
